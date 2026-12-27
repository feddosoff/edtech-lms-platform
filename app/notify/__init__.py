"""Приложение на телефоне (PWA) и push-уведомления без Telegram.

Сайт устанавливается на главный экран (manifest + service worker), уведомления — стандарт Web Push:
Android — сразу, iPhone (iOS 16.4+) — после «На экран Домой». Ключи VAPID создаются сами при первом
запуске и лежат в settings (notify.vapid), вписывать ничего не нужно.

    from app.notify import send
    send([user_id], "ДЗ проверено: 87%", "Урок 1. Квадратные уравнения", url="/course/lesson/5", kot="100ballov")
"""
import base64
import json
import threading

from flask import (Blueprint, current_app, g, has_request_context, jsonify, make_response, render_template, request,
                   send_from_directory, url_for)

from ..auth import STAFF, login_required
from ..db import connect, get_db
from ..mathtext import to_plain

bp = Blueprint("notify", __name__, template_folder="templates", static_folder="static", static_url_path="/app-static")
KOTS = ("privet", "napominanie", "100ballov", "streak", "grust", "dumaet")


# ---------- ключи VAPID ----------

def _b64(b):
    return base64.urlsafe_b64encode(b).rstrip(b"=").decode()


def vapid(con=None):
    """→ (закрытый ключ base64url, открытый ключ base64url). Создаётся один раз."""
    con = con or get_db()
    row = con.execute("SELECT value FROM settings WHERE key='notify.vapid'").fetchone()
    if row:
        d = json.loads(row["value"] if hasattr(row, "keys") else row[0])
        return d["private"], d["public"]
    from cryptography.hazmat.primitives import serialization
    from cryptography.hazmat.primitives.asymmetric import ec
    key = ec.generate_private_key(ec.SECP256R1())
    priv = _b64(key.private_numbers().private_value.to_bytes(32, "big"))
    pub = _b64(key.public_key().public_bytes(serialization.Encoding.X962, serialization.PublicFormat.UncompressedPoint))
    con.execute("INSERT OR IGNORE INTO settings(key, value) VALUES ('notify.vapid', ?)",
                (json.dumps({"private": priv, "public": pub}),))
    con.commit()
    return vapid(con)


# ---------- отправка ----------

def send(user_ids, title, body="", url="/", kot="privet", tag=None):
    """Push всем устройствам этих пользователей. В веб-запросе не ждёт ответа: отправка идёт в отдельном потоке.
    Вне запроса (консольные команды, спасение записей) отправляем сразу: поток умер бы вместе с командой."""
    title, body = to_plain(title), to_plain(body)     # уведомления без KaTeX: формулы — текстом, без $ (r30)
    user_ids = [u for u in set(user_ids or []) if u]
    if not user_ids:
        return 0
    try:                                     # копия для Android-приложения (оно забирает уведомления само)
        from ..mobile import queue
        queue(user_ids, title, body, url, kot if kot in KOTS else "privet", tag)
    except Exception:  # noqa: BLE001 — приложение не должно ломать обычные уведомления
        current_app.logger.exception("app inbox")
    con = get_db()
    q = ",".join("?" * len(user_ids))
    subs = [dict(r) for r in con.execute(f"SELECT id, endpoint, p256dh, auth FROM push_subs WHERE user_id IN ({q})",
                                         user_ids)]
    if not subs:
        return 0
    priv, _ = vapid(con)
    base = current_app.config.get("BASE_URL") or (request.host_url.rstrip("/") if has_request_context() else "")
    payload = json.dumps({"title": title[:120], "body": body[:240], "url": url, "tag": tag or url,
                          "icon": f"/app-static/kot_{kot if kot in KOTS else 'privet'}.png",
                          "badge": "/app-static/badge-96.png"}, ensure_ascii=False)
    claims_sub = base if base.startswith("https://") else "mailto:admin@example.org"
    job = (subs, payload, priv, claims_sub, current_app.config["DATABASE"])
    if current_app.config.get("TESTING") or not has_request_context():
        _deliver(*job)
    else:
        threading.Thread(target=_deliver, args=job, daemon=True).start()
    return len(subs)


def _deliver(subs, payload, priv, sub_claim, db_path):
    from pywebpush import WebPushException, webpush
    ok, dead = [], []
    for s in subs:
        try:
            webpush({"endpoint": s["endpoint"], "keys": {"p256dh": s["p256dh"], "auth": s["auth"]}}, payload,
                    vapid_private_key=priv, vapid_claims={"sub": sub_claim}, timeout=8, ttl=86400)
            ok.append(s["id"])
        except WebPushException as e:
            code = getattr(e.response, "status_code", None)
            if code in (404, 410):          # подписка больше не существует (удалили приложение, сбросили разрешение)
                dead.append(s["id"])
        except Exception:                   # сеть и т.п.: просто пропускаем, в следующий раз получится
            pass
    if ok or dead:
        con = connect(db_path)
        try:
            con.executemany("UPDATE push_subs SET last_ok=datetime('now') WHERE id=?", [(i,) for i in ok])
            con.executemany("DELETE FROM push_subs WHERE id=?", [(i,) for i in dead])
            con.commit()
        finally:
            con.close()


def staff_ids():
    return [r[0] for r in get_db().execute(
        f"SELECT id FROM users WHERE active=1 AND role IN ({','.join('?' * len(STAFF))})", STAFF)]


# ---------- маршруты ----------

@bp.get("/manifest.webmanifest")
def manifest():
    data = {
        "name": current_app.config["BRAND"], "short_name": current_app.config["BRAND_SHORT"], "lang": "ru", "start_url": "/?app=1", "scope": "/",
        "display": "standalone", "background_color": "#0f1115", "theme_color": "#171a21",
        "description": "Уроки, ДЗ и проверка — " + current_app.config["BRAND"],
        "icons": [
            {"src": "/app-static/icon-192.png", "sizes": "192x192", "type": "image/png", "purpose": "any"},
            {"src": "/app-static/icon-512.png", "sizes": "512x512", "type": "image/png", "purpose": "any"},
            {"src": "/app-static/icon-maskable-192.png", "sizes": "192x192", "type": "image/png", "purpose": "maskable"},
            {"src": "/app-static/icon-maskable-512.png", "sizes": "512x512", "type": "image/png", "purpose": "maskable"},
        ],
    }
    resp = make_response(json.dumps(data, ensure_ascii=False))
    resp.headers["Content-Type"] = "application/manifest+json; charset=utf-8"
    return resp


@bp.get("/sw.js")
def service_worker():
    resp = send_from_directory(bp.static_folder, "sw.js", mimetype="application/javascript", max_age=0)
    resp.headers["Service-Worker-Allowed"] = "/"
    resp.headers["Cache-Control"] = "no-cache"
    return resp


@bp.get("/offline")
def offline():
    return render_template("notify/offline.html")


@bp.get("/notifications")
@login_required()
def settings_page():
    n = get_db().execute("SELECT COUNT(*) FROM push_subs WHERE user_id=?", (g.user["id"],)).fetchone()[0]
    return render_template("notify/settings.html", n_devices=n)


@bp.get("/push/key")
@login_required()
def push_key():
    return jsonify(key=vapid()[1])


@bp.post("/push/subscribe")
@login_required()
def push_subscribe():
    d = request.get_json(silent=True) or {}
    ep, keys = str(d.get("endpoint") or ""), d.get("keys") or {}
    if not ep.startswith("https://") or len(ep) > 1000 or not keys.get("p256dh") or not keys.get("auth"):
        return jsonify(ok=False), 400
    con = get_db()
    con.execute("""INSERT INTO push_subs(user_id, endpoint, p256dh, auth, ua) VALUES (?,?,?,?,?)
                   ON CONFLICT(endpoint) DO UPDATE SET user_id=excluded.user_id, p256dh=excluded.p256dh,
                   auth=excluded.auth, ua=excluded.ua""",
                (g.user["id"], ep, str(keys["p256dh"])[:200], str(keys["auth"])[:100],
                 (request.headers.get("User-Agent") or "")[:200]))
    con.commit()
    return jsonify(ok=True)


@bp.post("/push/unsubscribe")
@login_required()
def push_unsubscribe():
    ep = str((request.get_json(silent=True) or {}).get("endpoint") or "")
    con = get_db()
    con.execute("DELETE FROM push_subs WHERE endpoint=? AND user_id=?", (ep, g.user["id"]))
    con.commit()
    return jsonify(ok=True)


@bp.post("/push/test")
@login_required()
def push_test():
    n = send([g.user["id"]], "Уведомления включены", "Сюда буду присылать оценки за ДЗ.", url="/",
             kot="privet", tag="test")
    return jsonify(ok=True, devices=n)

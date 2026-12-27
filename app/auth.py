"""Вход по личной ссылке, роли, защита форм (CSRF).

Ссылка вида https://сайт/k/<токен>. В базе хранится только sha256 токена,
поэтому ссылку можно показать лишь в момент выдачи; потерял — выдаём новую,
старая перестаёт работать, все устройства выходят (users.sv + 1).
"""
import hashlib
import hmac
import re
import secrets
from datetime import datetime, timedelta, timezone
from functools import wraps

from flask import (Blueprint, abort, current_app, g, redirect, render_template,
                   request, session, url_for)

from werkzeug.security import check_password_hash, generate_password_hash

from .db import get_db, log_event

bp = Blueprint("auth", __name__)

STAFF = ("curator", "owner")
ROLE_NAMES = {"student": "ученик", "curator": "помощник", "owner": "преподаватель"}


def new_token():
    return secrets.token_urlsafe(21)  # 28 символов, как в старом сайте


def hash_token(token):
    return hashlib.sha256(token.encode()).hexdigest()


def login_url(token):
    # заголовку Host не верим: адрес только из настроек (BASE_URL, затем SITE_URL), иначе ссылка без домена
    base = current_app.config.get("BASE_URL") or current_app.config.get("SITE_URL") or ""
    return f"{base}/k/{token}"


def issue_link(user_id):
    """Выдаёт новую ссылку пользователю и закрывает все его старые сессии."""
    token = new_token()
    db = get_db()
    db.execute("UPDATE users SET token_hash=?, sv=sv+1 WHERE id=?", (hash_token(token), user_id))
    db.commit()
    return token


ALLOWED_USER_FIELDS = frozenset({"phone", "email", "tg_id", "tg_username", "active", "data", "group_id", "exam"})


def create_user(db, role, name, **fields):
    bad = set(fields) - ALLOWED_USER_FIELDS
    if bad:
        raise ValueError(f"Disallowed user fields: {sorted(bad)}")
    token = new_token()
    cols = ["role", "name", "token_hash"] + list(fields)
    vals = [role, name, hash_token(token)] + list(fields.values())
    cur = db.execute(f"INSERT INTO users({','.join(cols)}) VALUES ({','.join('?' * len(cols))})", vals)
    return cur.lastrowid, token


# ---------- текущий пользователь ----------

def load_user():
    g.user = None
    uid = session.get("uid")
    if not uid:
        return
    row = get_db().execute("SELECT * FROM users WHERE id=? AND active=1", (uid,)).fetchone()
    if row is None or row["sv"] != session.get("sv"):
        session.clear()
        return
    g.user = row
    # «был(а) на сайте» — не чаще раза в 10 минут, чтобы не писать в базу на каждый запрос
    from datetime import datetime, timedelta, timezone
    edge = (datetime.now(timezone.utc) - timedelta(minutes=10)).strftime("%Y-%m-%d %H:%M:%S")
    if not row["last_seen"] or row["last_seen"] < edge:
        touch(uid)


def touch(uid):
    """«Был(а) на сайте». Если база занята (например, идёт разбор большого пакета) — просто пропускаем:
    из-за этой отметки нельзя не пустить человека на сайт."""
    import sqlite3
    db = get_db()
    try:
        db.execute("PRAGMA busy_timeout=2000")
        db.execute("UPDATE users SET last_seen=datetime('now') WHERE id=?", (uid,))
        db.commit()
    except sqlite3.OperationalError:
        db.rollback()
    finally:
        db.execute("PRAGMA busy_timeout=15000")


def login_required(*roles):
    def deco(fn):
        @wraps(fn)
        def inner(*a, **kw):
            if g.user is None:
                return redirect(url_for("core.index"))
            if roles and g.user["role"] not in roles:
                abort(403)
            return fn(*a, **kw)
        return inner
    return deco


staff_required = login_required(*STAFF)
owner_required = login_required("owner")


# ---------- CSRF ----------

def csrf_token():
    if "csrf" not in session:
        session["csrf"] = secrets.token_urlsafe(24)
    return session["csrf"]


def check_csrf():
    if request.method in ("GET", "HEAD", "OPTIONS"):
        return
    if request.endpoint in (None, "static"):
        return
    if request.endpoint == "mobile.unpair":   # приложение: вход по ключу в заголовке X-App-Key, без cookie
        return
    if request.endpoint == "shop.prodamus_notify":   # уведомление Продамуса: без cookie, защищено подписью Sign
        return
    if request.endpoint == "crm.bot_lead":            # заявка из бота: без cookie, принимается только с этого же сервера
        return
    if request.endpoint == "schedule.calls_webhook":   # вебхук звонков: без cookie, защищено подписью X-Calls-Signature
        return
    sent = request.form.get("_csrf") or request.headers.get("X-CSRF", "")
    if not sent or not hmac.compare_digest(sent, session.get("csrf", "")):
        abort(400, "Форма устарела — обнови страницу и попробуй ещё раз.")


# ---------- телефон и PIN ----------

PIN_MAX_FAILS = 5          # неверных PIN подряд → блокировка этого пользователя
PIN_LOCK_MIN = 15
IP_MAX_FAILS = 20          # неудачных попыток входа с одного IP за IP_WINDOW_MIN (таблица login_fails)
IP_WINDOW_MIN = 15
PENDING_MIN = 10           # сколько живёт шаг «телефон принят, жду PIN»
_TS = "%Y-%m-%d %H:%M:%S"


def normalize_phone(raw):
    """'8 (999) 123-45-67', '+7 999 ...', '7999...', '9991234567' → '+79991234567'; иначе None."""
    raw = (raw or "").strip()
    if not raw or re.search(r"[^\d\s()+\-.]", raw) or raw.count("+") > 1 or ("+" in raw and not raw.startswith("+")):
        return None
    d = re.sub(r"\D", "", raw)
    if len(d) == 11 and d[0] in "78":
        d = d[1:]
    elif len(d) != 10:
        return None
    return "+7" + d


def trivial_pin(pin):
    if len(set(pin)) == 1:
        return True
    ds = [int(c) for c in pin]
    if {b - a for a, b in zip(ds, ds[1:])} in ({1}, {-1}):
        return True
    if pin[:2] == pin[2:]:
        return True
    return pin in ("2580", "1357", "2468", "1379")


def client_ip():
    """За Caddy настоящий адрес — последний в X-Forwarded-For (его дописывает сам Caddy)."""
    xff = request.headers.get("X-Forwarded-For", "")
    return (xff.split(",")[-1].strip() if xff else request.remote_addr or "")[:64]


def _now_utc():
    return datetime.now(timezone.utc).replace(tzinfo=None)


def _fail_key(kind, ip):
    """Отдельный счётчик на каждый вид попыток: неверные ссылки не блокируют вход по PIN (и наоборот)."""
    return ip if kind == "pin" else f"{kind}:{ip}"


def ip_blocked(kind="pin"):
    db = get_db()
    edge = (_now_utc() - timedelta(minutes=IP_WINDOW_MIN)).strftime(_TS)
    db.execute("DELETE FROM login_fails WHERE at<?", (edge,))
    n = db.execute("SELECT COUNT(*) FROM login_fails WHERE ip=? AND at>=?",
                   (_fail_key(kind, client_ip()), edge)).fetchone()[0]
    return n >= IP_MAX_FAILS


def ip_fail(kind="pin"):
    db = get_db()
    db.execute("INSERT INTO login_fails(ip, at) VALUES (?,?)", (_fail_key(kind, client_ip()), _now_utc().strftime(_TS)))
    db.commit()


def locked_minutes(row):
    """Сколько минут ещё заблокирован пользователь (0 — не заблокирован)."""
    until = row["pin_locked_until"]
    if not until:
        return 0
    left = (datetime.strptime(until, _TS) - _now_utc()).total_seconds()
    return int(left // 60) + 1 if left > 0 else 0


def start_session(row, via):
    session.clear()
    session.permanent = True
    session["uid"] = row["id"]
    session["sv"] = row["sv"]
    touch(row["id"])
    log_event("login", row["id"], via=via)


def _pending_user():
    """Пользователь, чей телефон приняли на первом шаге (по сессии, не по скрытому полю)."""
    uid, ts = session.get("pin_uid"), session.get("pin_ts")
    if not uid or not ts:
        return None
    try:
        if _now_utc() - datetime.strptime(ts, _TS) > timedelta(minutes=PENDING_MIN):
            return None
    except ValueError:
        return None
    return get_db().execute("SELECT * FROM users WHERE id=? AND active=1", (uid,)).fetchone()


def _forget_pending():
    session.pop("pin_uid", None)
    session.pop("pin_ts", None)


def _login_page(step="phone", error=None, phone="", code=200):
    return render_template("core/login.html", step=step, error=error, phone=phone), code


MSG_TOO_MANY = "Слишком много попыток. Подождите 15 минут и попробуйте снова."
MSG_NEED_LINK = ("Сначала войдите по личной ссылке от преподавателя, потом задайте PIN в разделе «Мой PIN». "
                 "По номеру телефона первый PIN не задаётся.")


@bp.route("/login", methods=["GET", "POST"])
def login():
    """Шаг 1: телефон. Дальше — только /login/pin (PIN уже задан). Первый PIN — только из сессии («Мой PIN»)."""
    if request.method == "GET":
        if g.user is not None:
            return redirect(url_for("core.index"))
        _forget_pending()
        return _login_page()
    if ip_blocked():
        return _login_page(error=MSG_TOO_MANY, code=429)
    # перебор номеров - свой счётчик, отдельно от PIN и ссылок. Телефон с PIN при нём всё равно идёт на шаг PIN.
    phone_limited = ip_blocked("phone")
    raw = request.form.get("phone", "")
    phone = normalize_phone(raw)
    row = None
    if phone:
        row = get_db().execute("SELECT * FROM users WHERE phone=? AND active=1", (phone,)).fetchone()
    if row is not None and row["role"] != "student" and not row["pin_hash"]:
        row = None       # сотрудник без PIN: по номеру не пускаем (PIN задаётся в кабинете), сообщение как у неизвестного номера
    if phone_limited and (row is None or not row["pin_hash"]):
        return _login_page(error=MSG_TOO_MANY, phone=raw[:30], code=429)
    if row is not None and not row["pin_hash"]:
        # ученик без PIN: первый PIN задаётся только изнутри сессии (по личной ссылке), по одному номеру — нельзя.
        # Это перебор номеров: счётчик «phone», счётчик неверных PIN не тратится.
        ip_fail("phone")
        return _login_page(error=MSG_NEED_LINK, phone=raw[:30])
    if row is None:
        ip_fail("phone")
        return _login_page(error="Этого номера нет в списке. Напишите преподавателю.", phone=raw[:30])
    if locked_minutes(row):
        return _login_page(error=MSG_TOO_MANY, phone=raw[:30], code=429)
    _forget_pending()
    session["pin_uid"] = row["id"]
    session["pin_ts"] = _now_utc().strftime(_TS)
    return redirect(url_for("auth.login_step"))


@bp.get("/login/next")
def login_step():
    row = _pending_user()
    if row is None or not row["pin_hash"]:      # без PIN на этом шаге не работаем: первый PIN — только в сессии
        _forget_pending()
        return redirect(url_for("auth.login"))
    return _login_page("pin")


@bp.post("/login/pin")
def login_pin():
    row = _pending_user()
    if row is None:
        return redirect(url_for("auth.login"))
    if not row["pin_hash"]:
        return redirect(url_for("auth.login_step"))
    if ip_blocked() or locked_minutes(row):
        return _login_page("pin", MSG_TOO_MANY, code=429)
    pin = (request.form.get("pin") or "").strip()
    db = get_db()
    if re.fullmatch(r"\d{4}", pin) and check_password_hash(row["pin_hash"], pin):
        db.execute("UPDATE users SET pin_fails=0, pin_locked_until=NULL WHERE id=?", (row["id"],))
        db.commit()
        start_session(row, "pin")
        return redirect(url_for("core.index"))
    ip_fail()
    # одним UPDATE: счётчик растёт атомарно, а блокировка ставится в том же запросе при достижении лимита
    lock_ts = (_now_utc() + timedelta(minutes=PIN_LOCK_MIN)).strftime(_TS)
    fails = db.execute(
        """UPDATE users SET pin_fails = CASE WHEN pin_fails+1 >= ? THEN 0 ELSE pin_fails+1 END,
                  pin_locked_until = CASE WHEN pin_fails+1 >= ? THEN ? ELSE pin_locked_until END
           WHERE id=? RETURNING pin_fails, pin_locked_until""",
        (PIN_MAX_FAILS, PIN_MAX_FAILS, lock_ts, row["id"])).fetchone()
    db.commit()
    if fails is None:                  # пользователя удалили между шагами — как истёкший вход
        _forget_pending()
        return redirect(url_for("auth.login"))
    if fails["pin_fails"] == 0:
        log_event("pin_locked", row["id"])
        _forget_pending()
        return _login_page("phone", MSG_TOO_MANY, code=429)
    return _login_page("pin", f"Неверный PIN. Осталось попыток: {PIN_MAX_FAILS - fails['pin_fails']}.")


@bp.route("/me/pin", methods=["GET", "POST"])
def my_pin():
    """«Мой PIN»: задать или сменить свой PIN (любая роль). Если PIN уже есть — нужен текущий."""
    if g.user is None:
        return redirect(url_for("auth.login"))
    row = g.user
    msg = err = None
    if request.method == "POST":
        f = request.form
        cur, a, b = (f.get("current") or "").strip(), (f.get("pin") or "").strip(), (f.get("pin2") or "").strip()
        db = get_db()
        if locked_minutes(row) or ip_blocked():
            err = MSG_TOO_MANY
        elif row["pin_hash"] and not (re.fullmatch(r"\d{4}", cur) and check_password_hash(row["pin_hash"], cur)):
            ip_fail()
            db.execute("""UPDATE users SET pin_fails = CASE WHEN pin_fails+1 >= ? THEN 0 ELSE pin_fails+1 END,
                          pin_locked_until = CASE WHEN pin_fails+1 >= ? THEN ? ELSE pin_locked_until END WHERE id=?""",
                       (PIN_MAX_FAILS, PIN_MAX_FAILS,
                        (_now_utc() + timedelta(minutes=PIN_LOCK_MIN)).strftime(_TS), row["id"]))
            db.commit()
            err = "Текущий PIN неверный."
        elif not re.fullmatch(r"\d{4}", a):
            err = "PIN — ровно 4 цифры."
        elif a != b:
            err = "Два PIN не совпали."
        elif trivial_pin(a):
            err = "Слишком простой PIN (как 0000 или 1234). Придумайте другой."
        else:
            db.execute("UPDATE users SET pin_hash=?, pin_fails=0, pin_locked_until=NULL WHERE id=?",
                       (generate_password_hash(a), row["id"]))
            db.commit()
            log_event("pin_change", row["id"])
            msg = "PIN сохранён."
            row = db.execute("SELECT * FROM users WHERE id=?", (row["id"],)).fetchone()
    return render_template("core/my_pin.html", has_pin=bool(row["pin_hash"]), msg=msg, err=err), (400 if err else 200)


# ---------- маршруты ----------

def guess_failed():
    """Неверная ссылка (/k/ или /p/). Верные ссылки этим не ограничиваются — ни одному классу за одним NAT-адресом
    не закрыть вход. Перебор неверных токенов: после IP_MAX_FAILS неудач за IP_WINDOW_MIN минут 429."""
    if ip_blocked("link"):
        return render_template("core/bad_link.html"), 429
    ip_fail("link")
    return render_template("core/bad_link.html"), 404


@bp.get("/k/<token>")
def by_link(token):
    row = None
    if 10 <= len(token) <= 80:
        row = get_db().execute("SELECT * FROM users WHERE token_hash=? AND active=1",
                               (hash_token(token),)).fetchone()
    if row is None:
        return guess_failed()
    start_session(row, "link")
    return redirect(url_for("core.index"))


@bp.post("/logout")
def logout():
    session.clear()
    return redirect(url_for("core.index"))

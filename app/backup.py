"""Бэкап: снимок базы (безопасно при работающем сайте) + файл настроек -> platform-*.tar.gz.

Папка data/uploads (фото решений, PDF, файлы учеников) уходит отдельным архивом uploads-*.tar.gz.
Этот архив НЕ входит в platform-*.tar.gz.

Локально: BACKUP_DIR, архивы базы хранятся BACKUP_KEEP_DAYS дней; архивов файлов - не больше UPLOADS_KEEP_LOCAL,
после проверенной загрузки остаётся только самый новый. Перед архивом файлов на диске должно остаться
не меньше FREE_MARGIN сверх его размера (сервер на 40 ГБ).
В облако: бакет BACKUP_S3_BUCKET (ключи BACKUP_S3_KEY_ID / BACKUP_S3_SECRET). Если BACKUP_S3_BUCKET пуст,
берутся S3_* (старая схема). S3_* читает файловое хранилище (app/course/storage.py), поэтому при заданном
BACKUP_S3_BUCKET бэкап их не трогает и на файлы учеников не влияет.
В облаке пишем только в префикс backups/, и чистим только там и только архивы с точными именами программы
(platform-, uploads-), и только после проверенной загрузки того же вида в этом прогоне: архивы базы - BACKUP_KEEP_DAYS
дней, но не меньше DB_KEEP_CLOUD самых новых; архивы файлов - не больше UPLOADS_KEEP_CLOUD штук.

Сбой архива файлов (файл пропал, диск полон) не останавливает архив базы и его загрузку. Пропущенный или
сломанный архив файлов попадает в Log.problems: команда flask backup после всего выходит с кодом 1.
"""
import os
import re
import shutil
import sqlite3
import tarfile
import tempfile
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

PREFIX = "backups/"
MB = 1024 * 1024
GB = 1024 * MB
UPLOADS_KEEP_LOCAL = 2          # архивов файлов на диске (новый + один предыдущий до загрузки)
UPLOADS_KEEP_CLOUD = 7          # архивов файлов в бакете
DB_KEEP_CLOUD = 7               # архивов базы в бакете: самые новые не удаляются никогда
FREE_MARGIN = 5 * GB            # сверх размера архива файлов на диске должно оставаться столько же
# Точные имена архивов, которые создаёт программа. Чистка трогает только файлы с такими именами.
DB_ARCHIVE = re.compile(r"platform-\d{8}-\d{6}\.tar\.gz")
UPLOADS_ARCHIVE = re.compile(r"uploads-\d{8}-\d{6}\.tar\.gz")
LEGACY_ARCHIVE = re.compile(r"legacy-\d{8}-\d{6}\.tar\.gz")


class Log(list):
    """Строки отчёта. problems - то, из-за чего ночной запуск должен завершиться с ошибкой."""

    def __init__(self):
        super().__init__()
        self.problems = []


def s3_settings(cfg):
    """Настройки бакета для бэкапов или None, если бакет не задан.

    Частичная настройка (есть бакет без ключа или ключ без бакета) - ошибка, а не тихий откат к локальной копии.
    """
    if cfg.get("BACKUP_S3_BUCKET"):
        s = {"bucket": cfg["BACKUP_S3_BUCKET"], "endpoint": cfg["BACKUP_S3_ENDPOINT"],
             "region": cfg["BACKUP_S3_REGION"], "key_id": cfg["BACKUP_S3_KEY_ID"],
             "secret": cfg["BACKUP_S3_SECRET"], "source": "BACKUP_S3_"}
    elif cfg.get("BACKUP_S3_KEY_ID") or cfg.get("BACKUP_S3_SECRET"):
        raise RuntimeError("Задан BACKUP_S3_KEY_ID или BACKUP_S3_SECRET, но не задан BACKUP_S3_BUCKET")
    elif cfg.get("S3_BUCKET"):
        s = {"bucket": cfg["S3_BUCKET"], "endpoint": cfg["S3_ENDPOINT"], "region": cfg["S3_REGION"],
             "key_id": cfg["S3_KEY_ID"], "secret": cfg["S3_SECRET"], "source": "S3_"}
    else:
        return None
    if not s["key_id"] or not s["secret"]:
        raise RuntimeError(f"Неполные {s['source']}-настройки бакета: нет ключа или секрета")
    return s


def _stamp():
    return datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S")


def _snapshot(db_path, dst):
    src = sqlite3.connect(db_path)
    out = sqlite3.connect(dst)
    try:
        src.backup(out)
    finally:
        out.close()
        src.close()
    chk = sqlite3.connect(dst)
    try:
        if chk.execute("PRAGMA integrity_check").fetchone()[0] != "ok":
            raise RuntimeError("Снимок базы не прошёл проверку целостности")
    finally:
        chk.close()


def make_archive(cfg, stamp):
    out_dir = Path(cfg["BACKUP_DIR"])
    out_dir.mkdir(parents=True, exist_ok=True)
    archive = out_dir / f"platform-{stamp}.tar.gz"
    with tempfile.TemporaryDirectory() as tmp:
        snap = Path(tmp) / "platform.db"
        _snapshot(cfg["DATABASE"], snap)
        with tarfile.open(archive, "w:gz") as tar:
            tar.add(snap, arcname="platform.db")
            env = Path(cfg["ENV_FILE"])
            if env.is_file():
                tar.add(env, arcname="env")
    archive.chmod(0o600)
    return archive


def uploads_dir(cfg):
    return Path(cfg["DATA_DIR"]) / "uploads"


def uploads_size(folder):
    """(число файлов, байт) в папке uploads. Не считает симлинки. Файл, который исчез по пути, пропускается."""
    files, size = 0, 0
    for root, _dirs, names in os.walk(folder):
        for name in names:
            p = Path(root) / name
            try:
                if p.is_file() and not p.is_symlink():
                    size += p.stat().st_size
                    files += 1
            except OSError:
                continue
    return files, size


def make_uploads_archive(cfg, stamp):
    """Архив data/uploads: (путь, None) или (None, причина). При ошибке частичный файл удаляется."""
    out_dir = Path(cfg["BACKUP_DIR"])
    out_dir.mkdir(parents=True, exist_ok=True)
    archive = out_dir / f"uploads-{stamp}.tar.gz"
    # строится под временным именем (не совпадает с именами архивов), переименовывается, когда готов
    part = out_dir / f".uploads-{stamp}.tar.gz.part"
    try:
        with tarfile.open(part, "w:gz") as tar:
            tar.add(uploads_dir(cfg), arcname="uploads")
        part.chmod(0o600)
        os.replace(part, archive)
    except Exception as exc:          # файл пропал во время архивации, диск полон и т.п.
        part.unlink(missing_ok=True)
        return None, f"{type(exc).__name__}: {exc}"
    return archive, None


def _our_files(folder, rx):
    """Файлы прямо в папке с точным именем архива программы. Папки, подпапки, симлинки и чужие имена не берём."""
    if not Path(folder).is_dir():
        return []
    return sorted(p for p in Path(folder).iterdir()
                  if rx.fullmatch(p.name) and p.is_file() and not p.is_symlink())


def prune_uploads_local(cfg, keep):
    """Оставить на диске не больше keep архивов файлов (самые новые; имя со штампом сортируется по времени)."""
    files = _our_files(cfg["BACKUP_DIR"], UPLOADS_ARCHIVE)
    removed = 0
    for f in files[:max(0, len(files) - keep)]:
        f.unlink()
        removed += 1
    return removed


def prune_local(cfg):
    limit = time.time() - cfg["BACKUP_KEEP_DAYS"] * 86400
    removed = 0
    # старые архивы legacy-*.tar.gz тоже чистим. uploads-* считаются по количеству.
    for rx in (DB_ARCHIVE, LEGACY_ARCHIVE):
        for f in _our_files(cfg["BACKUP_DIR"], rx):
            if f.stat().st_mtime < limit:
                f.unlink()
                removed += 1
    return removed


def _s3(s):
    import boto3  # ставится из requirements.txt
    return boto3.client("s3", endpoint_url=s["endpoint"], region_name=s["region"],
                        aws_access_key_id=s["key_id"], aws_secret_access_key=s["secret"])


def prune_cloud(cfg, s3, bucket, verified):
    """Чистка backups/ только для видов архивов, проверенно загруженных в этом прогоне (verified: {"platform"}, {"uploads"}).
    Архивы базы: самые новые DB_KEEP_CLOUD не удаляются никогда, остальные - старше BACKUP_KEEP_DAYS дней.
    Архивы файлов: не больше UPLOADS_KEEP_CLOUD самых новых. Чужие имена и подпапки не трогаем."""
    if not verified:
        return 0
    limit = datetime.now(timezone.utc) - timedelta(days=cfg["BACKUP_KEEP_DAYS"])
    objs = []
    for page in s3.get_paginator("list_objects_v2").paginate(Bucket=bucket, Prefix=PREFIX):
        objs.extend(page.get("Contents", []))
    mine = {"platform": [], "uploads": []}
    for o in objs:
        if not o["Key"].startswith(PREFIX):
            continue
        name = o["Key"][len(PREFIX):]
        if "/" in name:
            continue
        if "platform" in verified and DB_ARCHIVE.fullmatch(name):
            mine["platform"].append(o)
        elif "uploads" in verified and UPLOADS_ARCHIVE.fullmatch(name):
            mine["uploads"].append(o)
    dbs = sorted(mine["platform"], key=lambda o: o["LastModified"], reverse=True)
    ups = sorted(mine["uploads"], key=lambda o: o["LastModified"], reverse=True)
    victims = [o for o in dbs[DB_KEEP_CLOUD:] if o["LastModified"] < limit]
    victims += ups[UPLOADS_KEEP_CLOUD:]
    for o in victims:
        s3.delete_object(Bucket=bucket, Key=o["Key"])
    return len(victims)


def _upload_one(s3, s, archive, log):
    """Загрузка одного архива и проверка размера в бакете. True - архив проверен."""
    key = PREFIX + archive.name
    try:
        s3.upload_file(str(archive), s["bucket"], key)
        size_there = int(s3.head_object(Bucket=s["bucket"], Key=key)["ContentLength"])
        if size_there != archive.stat().st_size:
            raise RuntimeError(f"в бакете {size_there} байт, локально {archive.stat().st_size}")
    except Exception as exc:
        log.problems.append(archive.name)
        log.append(f"ВНИМАНИЕ: не загружено в бакет {archive.name}: {type(exc).__name__}: {exc}")
        return False
    return True


def _cloud(cfg, s, archive, kind, log):
    """Один архив в облако. Очистка бакета - только того же вида и только после проверенной загрузки.
    Любая ошибка (клиент, список, удаление) - проблема в отчёте; отчёт и локальная очистка остаются."""
    try:
        s3 = _s3(s)
        ok = _upload_one(s3, s, archive, log)
    except Exception as exc:
        log.problems.append(archive.name)
        log.append(f"ВНИМАНИЕ: бакет недоступен, {archive.name} не загружен: {type(exc).__name__}: {exc}")
        return False
    if not ok:
        log.append(f"Очистка бакета ({kind}) пропущена: архив не загружен и не проверен")
        return False
    log.append(f"Загружено в бакет {s['bucket']} ({s['source']}): {PREFIX + archive.name}")
    try:
        removed = prune_cloud(cfg, s3, s["bucket"], {kind})
        log.append(f"В бакете удалено старых архивов ({kind}): {removed}")
    except Exception as exc:
        log.problems.append(kind)
        log.append(f"ВНИМАНИЕ: очистка бакета не выполнена ({kind}): {type(exc).__name__}: {exc}")
    return True


def _skip_uploads(log, text):
    log.append(f"ВНИМАНИЕ: {text}")
    log.problems.append("uploads")


def _make_uploads(cfg, stamp, log):
    udir = uploads_dir(cfg)
    if not udir.is_dir():
        log.append("Папки data/uploads нет - архив файлов не нужен")
        return None
    files, size = uploads_size(udir)
    log.append(f"Файлы учеников (data/uploads): {files} шт., {size // MB} МБ")
    limit_mb = cfg["BACKUP_UPLOADS_MAX_MB"]
    if size > limit_mb * MB:
        _skip_uploads(log, f"Архив файлов НЕ сделан: {size // MB} МБ больше лимита BACKUP_UPLOADS_MAX_MB={limit_mb}")
        return None
    out_dir = Path(cfg["BACKUP_DIR"])
    out_dir.mkdir(parents=True, exist_ok=True)
    prune_uploads_local(cfg, keep=UPLOADS_KEEP_LOCAL - 1)     # место под новый: не больше двух архивов файлов на диске
    free = shutil.disk_usage(out_dir).free
    if free < size + FREE_MARGIN:
        _skip_uploads(log, f"Архив файлов НЕ сделан: на диске свободно {free // MB} МБ, нужно {(size + FREE_MARGIN) // MB} МБ "
                           f"(размер файлов + 5 ГБ)")
        return None
    archive, err = make_uploads_archive(cfg, stamp)
    if archive is None:
        _skip_uploads(log, f"Архив файлов НЕ сделан, частичный файл удалён: {err}")
        return None
    log.append(f"Архив файлов: {archive} ({archive.stat().st_size // MB} МБ, {files} файлов)")
    return archive


def run_backup(cfg, upload=True, uploads=True):
    """Бэкап базы (всегда), архив файлов (если uploads), загрузка (если upload). Возвращает Log.

    Порядок: архив базы -> локальная очистка -> загрузка базы -> архив файлов (под временным именем) -> загрузка файлов.
    Очистка в бакете - только после проверенной загрузки того же вида в этом прогоне.
    """
    log = Log()
    if not Path(cfg["DATABASE"]).is_file():
        log.append("Базы ещё нет — бэкапить нечего")
        return log
    # Настройки проверяем до создания архивов: частичная настройка не должна оставлять полу-бэкап.
    s = s3_settings(cfg) if upload else None
    stamp = _stamp()
    archive = make_archive(cfg, stamp)
    log.append(f"Архив: {archive} ({archive.stat().st_size // 1024} КБ)")
    log.append(f"Удалено старых локально: {prune_local(cfg)}")
    if upload and s is not None:
        _cloud(cfg, s, archive, "platform", log)
    ua = _make_uploads(cfg, stamp, log) if uploads else None
    prune_uploads_local(cfg, keep=UPLOADS_KEEP_LOCAL)
    if upload:
        if s is None:
            log.append("Object Storage не настроен (BACKUP_S3_BUCKET в .env) — копия только на сервере")
        elif ua is not None and _cloud(cfg, s, ua, "uploads", log):
            prune_uploads_local(cfg, keep=1)        # проверенная загрузка: локально остаётся только самый новый
    return log

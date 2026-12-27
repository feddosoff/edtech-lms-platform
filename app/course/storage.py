"""Файлы (фото решений, PDF к урокам): Yandex Object Storage, а без ключей — папка DATA_DIR/uploads.

Бакет: FILES_BUCKET из .env, иначе S3_BUCKET (тот же, что для бэкапов; файлы лежат под files/).
Ученику файл отдаётся только через /course/file/<id> после проверки доступа: для S3 —
перенаправление на ссылку, которая живёт 10 минут.
"""
import os
import secrets
from pathlib import Path

from flask import current_app, redirect, send_file

PREFIX = "files/"
ALLOWED = {"image/jpeg": "jpg", "image/png": "png", "image/webp": "webp", "image/heic": "heic",
           "image/heif": "heif", "application/pdf": "pdf",
           "image/svg+xml": "svg"}  # svg — только рисунки базы задач, очищенные при импорте
MAX_BYTES = 15 * 1024 * 1024


def _bucket():
    cfg = current_app.config
    return cfg.get("FILES_BUCKET") or os.environ.get("FILES_BUCKET") or cfg.get("S3_BUCKET")


def _s3():
    import boto3
    cfg = current_app.config
    return boto3.client("s3", endpoint_url=cfg["S3_ENDPOINT"], region_name=cfg["S3_REGION"],
                        aws_access_key_id=cfg["S3_KEY_ID"], aws_secret_access_key=cfg["S3_SECRET"])


def _use_s3():
    cfg = current_app.config
    return bool(_bucket() and cfg.get("S3_KEY_ID") and cfg.get("S3_SECRET")) and not cfg.get("TESTING")


def _local(key):
    base = (Path(current_app.config["DATA_DIR"]) / "uploads").resolve()
    target = (base / key).resolve()
    if not target.is_relative_to(base):
        raise ValueError("Invalid storage key")
    return target


def _signature_ok(mime, data):
    """Первые байты должны соответствовать заявленному типу: иначе в «фото» может уехать HTML или скрипт."""
    head = data[:12]
    if mime == "image/jpeg":
        return head[:3] == b"\xff\xd8\xff"
    if mime == "image/png":
        return head[:8] == b"\x89PNG\r\n\x1a\n"
    if mime == "image/webp":
        return head[:4] == b"RIFF" and head[8:12] == b"WEBP"
    if mime in ("image/heic", "image/heif"):
        return head[4:8] == b"ftyp"
    if mime == "application/pdf":
        return head[:5] == b"%PDF-"
    return False


IMAGE_MIMES = ("image/jpeg", "image/png", "image/webp", "image/heic", "image/heif")


def sniff_mime(data, declared=None):
    """Тип картинки по содержимому: заявленный, если его сигнатура совпадает, иначе первый подходящий из
    IMAGE_MIMES. None — содержимое не похоже ни на одну поддерживаемую картинку."""
    if declared in IMAGE_MIMES and _signature_ok(declared, data):
        return declared
    return next((m for m in IMAGE_MIMES if _signature_ok(m, data)), None)


def save(stream, mime, trusted=False):
    """Сохраняет файл, возвращает (ключ, размер). Бросает ValueError с понятным текстом.
    trusted=True — только для файлов, которые сделал сам импорт базы задач (SVG-рисунки очищены при импорте)."""
    ext = ALLOWED.get(mime)
    if not ext or (mime == "image/svg+xml" and not trusted):
        raise ValueError("Можно прикрепить фото (jpg, png, heic) или PDF")
    data = stream.read(MAX_BYTES + 1)
    if len(data) > MAX_BYTES:
        raise ValueError("Файл больше 15 МБ")
    if not data:
        raise ValueError("Файл пустой")
    if not trusted and not _signature_ok(mime, data):
        raise ValueError("Файл не похож на фото или PDF того типа, что указан. Пришли файл ещё раз.")
    key = f"{PREFIX}{secrets.token_urlsafe(16)}.{ext}"
    if _use_s3():
        _s3().put_object(Bucket=_bucket(), Key=key, Body=data, ContentType=mime)
    else:
        path = _local(key)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
    return key, len(data)


def serve(row):
    if _use_s3():
        url = _s3().generate_presigned_url("get_object", ExpiresIn=600, Params={
            "Bucket": _bucket(), "Key": row["storage_key"], "ResponseContentType": row["mime"] or "application/octet-stream",
            "ResponseContentDisposition": "attachment" if row["mime"] == "image/svg+xml" else "inline"})
        return redirect(url)
    return send_file(_local(row["storage_key"]), mimetype=row["mime"], download_name=row["name"], max_age=600,
                     as_attachment=row["mime"] == "image/svg+xml")      # SVG не открываем в браузере на нашем адресе


def read(row):
    """Байты файла (для выгрузки базы задач)."""
    if _use_s3():
        return _s3().get_object(Bucket=_bucket(), Key=row["storage_key"])["Body"].read()
    return _local(row["storage_key"]).read_bytes()

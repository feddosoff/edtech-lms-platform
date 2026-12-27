"""Настройки из файла .env и переменных окружения (путь к файлу: APP_ENV_FILE, запасной LMS_ENV_FILE)."""
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def load_env_file(path):
    """Простой разбор .env: KEY=value, # комментарии. Переменные окружения важнее файла."""
    p = Path(path)
    if not p.is_file():
        return
    for line in p.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))


def env_file_path():
    return os.environ.get("APP_ENV_FILE") or os.environ.get("LMS_ENV_FILE") or ROOT / ".env"


def build_config():
    load_env_file(env_file_path())
    data_dir = Path(os.environ.get("DATA_DIR", ROOT / "data"))
    debug = os.environ.get("FLASK_DEBUG") == "1"
    secret = os.environ.get("SECRET_KEY", "")
    if not secret:
        if not debug:
            raise RuntimeError("Не задан SECRET_KEY в .env")
        secret = "dev-only-secret"
    return {
        "SECRET_KEY": secret,
        "DATA_DIR": str(data_dir),
        "DATABASE": os.environ.get("DATABASE", str(data_dir / "platform.db")),
        "BASE_URL": os.environ.get("BASE_URL", "").rstrip("/"),
        "ENV_FILE": str(env_file_path()),
        "BACKUP_DIR": os.environ.get("BACKUP_DIR", str(data_dir / "backups")),
        "BACKUP_KEEP_DAYS": int(os.environ.get("BACKUP_KEEP_DAYS", "30")),
        # Бэкапы идут в свой бакет (BACKUP_S3_*). S3_* читает файловое хранилище (app/course/storage.py),
        # поэтому бэкапы их не трогают. Если BACKUP_S3_BUCKET пуст, бэкап берёт S3_* (старая схема).
        "BACKUP_S3_BUCKET": os.environ.get("BACKUP_S3_BUCKET", ""),
        "BACKUP_S3_ENDPOINT": os.environ.get("BACKUP_S3_ENDPOINT", "").strip() or "https://s3.example.com",
        "BACKUP_S3_REGION": os.environ.get("BACKUP_S3_REGION", "").strip() or "ru-6",
        "BACKUP_S3_KEY_ID": os.environ.get("BACKUP_S3_KEY_ID", ""),
        "BACKUP_S3_SECRET": os.environ.get("BACKUP_S3_SECRET", ""),
        # Папка data/uploads (файлы учеников) уходит отдельным архивом, если она не больше этого размера.
        "BACKUP_UPLOADS_MAX_MB": int(os.environ.get("BACKUP_UPLOADS_MAX_MB", "20480")),
        "S3_BUCKET": os.environ.get("S3_BUCKET", ""),
        "S3_ENDPOINT": os.environ.get("S3_ENDPOINT", "https://storage.yandexcloud.net"),
        "S3_REGION": os.environ.get("S3_REGION", "ru-central1"),
        "S3_KEY_ID": os.environ.get("S3_KEY_ID", ""),
        "S3_SECRET": os.environ.get("S3_SECRET", ""),
        "REC_S3_ENDPOINT": os.environ.get("REC_S3_ENDPOINT", "https://s3.example.com"),
        "REC_S3_REGION": os.environ.get("REC_S3_REGION", "ru-6"),
        "REC_S3_BUCKET": os.environ.get("REC_S3_BUCKET", "edtech-lms-records"),
        "REC_S3_KEY_ID": os.environ.get("REC_S3_KEY_ID", ""),
        "REC_S3_SECRET": os.environ.get("REC_S3_SECRET", ""),
        "BRAND": os.environ.get("BRAND", "EdTech LMS"),
        "BRAND_SHORT": os.environ.get("BRAND_SHORT", "Формула"),
        "TEACHER": os.environ.get("TEACHER", "Lead Instructor"),
        "CONTACT_URL": os.environ.get("CONTACT_URL", "https://t.me/example_channel"),
        "PRODAMUS_FORM_URL": os.environ.get("PRODAMUS_FORM_URL", ""),
        "PRODAMUS_SECRET": os.environ.get("PRODAMUS_SECRET", ""),
        "PRODAMUS_SYS": os.environ.get("PRODAMUS_SYS", ""),
        "SITE_URL": os.environ.get("SITE_URL", "").rstrip("/"),
        "LESSON_PRICE_RUB": int(os.environ.get("LESSON_PRICE_RUB", "").strip() or "9900"),   # группа, ₽ в месяц
        "PAY_REMIND_STUDENTS": os.environ.get("PAY_REMIND_STUDENTS", "0").strip() == "1",
        "TG_TOKEN": os.environ.get("TG_TOKEN", ""),
        "ACCESS_EXPIRY_REMINDERS": os.environ.get("ACCESS_EXPIRY_REMINDERS", "0").strip() == "1",
        "GAME_ENABLED": os.environ.get("GAME_ENABLED", "1").strip() == "1",
        "CALLS_EMBED": os.environ.get("CALLS_EMBED", "0").strip() == "1",
        "CALLS_ORIGINS": [o.strip().rstrip("/") for o in os.environ.get("CALLS_ORIGINS", "").split(",") if o.strip()],
        "CALLS_API_URL": os.environ.get("CALLS_API_URL", "").strip().rstrip("/") or "https://calls.example.com",
        "CALLS_API_KEY": os.environ.get("CALLS_API_KEY", "").strip(),
        "CALLS_WEBHOOK_SECRET": os.environ.get("CALLS_WEBHOOK_SECRET", "").strip(),
        "SESSION_COOKIE_NAME": "mp",
        "SESSION_COOKIE_HTTPONLY": True,
        "SESSION_COOKIE_SAMESITE": "Lax",
        "SESSION_COOKIE_SECURE": not debug,
        "PERMANENT_SESSION_LIFETIME": 60 * 60 * 24 * 365,
    }


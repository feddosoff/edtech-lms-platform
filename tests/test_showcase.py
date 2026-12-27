"""Standalone verification tests for the curated EdTech LMS showcase."""
from __future__ import annotations

import hashlib
import sqlite3
import sys
import tarfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from app import auth, backup, config, db  # noqa: E402
from app.course import autocheck  # noqa: E402
from app.plan import planlib  # noqa: E402


def test_all_57_migrations_apply_cleanly_and_idempotently(tmp_path: Path) -> None:
    files = sorted((ROOT / "app" / "migrations").glob("*.sql"))
    assert len(files) == 57, f"expected 57 migrations, got {len(files)}"

    db_path = tmp_path / "platform.db"
    first = db.migrate(db_path)
    second = db.migrate(db_path)
    assert all(f.name in first for f in files)
    assert len(first) == 58  # 57 SQL migrations + 1 Python data migration hook
    assert second == []

    conn = sqlite3.connect(db_path)
    try:
        tables = {
            row[0]
            for row in conn.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()
        }
        assert {"users", "events", "groups", "courses", "lessons"}.issubset(tables)
        assert conn.execute("PRAGMA foreign_key_check").fetchall() == []
    finally:
        conn.close()


def test_config_uses_sanitized_defaults(monkeypatch) -> None:
    monkeypatch.setenv("FLASK_DEBUG", "1")
    monkeypatch.delenv("SECRET_KEY", raising=False)
    cfg = config.build_config()
    assert cfg["REC_S3_BUCKET"] == "edtech-lms-records"
    assert cfg["CALLS_API_URL"] == "https://calls.example.com"
    assert cfg["BRAND"] == "EdTech LMS"


def test_auth_token_hashing_and_phone_normalization() -> None:
    tok = "sample_token_for_unit_test_123456"
    h1 = auth.hash_token(tok)
    h2 = auth.hash_token(tok)
    assert h1 == h2 and tok not in h1
    assert h1 == hashlib.sha256(tok.encode("utf-8")).hexdigest()

    assert auth.normalize_phone("8 (999) 123-45-67") == "+79991234567"
    assert auth.normalize_phone("+7 999 123 45 67") == "+79991234567"
    assert auth.normalize_phone("9991234567") == "+79991234567"
    assert auth.normalize_phone("invalid") is None


def test_backup_make_archive_creates_valid_sqlite_snapshot(tmp_path: Path) -> None:
    data_dir = tmp_path / "data"
    backup_dir = tmp_path / "backups"
    data_dir.mkdir()
    backup_dir.mkdir()
    db_path = data_dir / "platform.db"
    conn = sqlite3.connect(db_path)
    conn.execute("CREATE TABLE probe (id INTEGER PRIMARY KEY, val TEXT)")
    conn.execute("INSERT INTO probe (val) VALUES ('ok')")
    conn.commit()
    conn.close()

    cfg = {
        "DATA_DIR": data_dir,
        "DATABASE": db_path,
        "BACKUP_DIR": backup_dir,
        "ENV_FILE": tmp_path / ".env.missing",
    }
    archive = backup.make_archive(cfg, "20261227_000000")
    assert archive.exists() and archive.stat().st_size > 0
    with tarfile.open(archive, "r:gz") as tf:
        names = tf.getnames()
    assert any(name.endswith(".db") for name in names)


def test_autocheck_scientific_notation_and_one_off() -> None:
    parts = autocheck.parse_spec("а) 4,5·10^-3 Н")
    assert len(parts) == 1
    assert autocheck.ege_norm(" 0,75 ") == "0.75"
    assert autocheck.one_off("1234", "1244") is True
    assert autocheck.one_off("1234", "1299") is False


def test_planlib_hash_is_deterministic() -> None:
    assert planlib.hsh("week-1-task-a") == planlib.hsh("week-1-task-a")
    assert planlib.hsh("week-1-task-a") != planlib.hsh("week-1-task-b")

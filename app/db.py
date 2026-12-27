"""SQLite: подключение на запрос, WAL, миграции из app/migrations/NNN_*.sql."""
import json
import sqlite3
from pathlib import Path

from flask import current_app, g

MIGRATIONS = Path(__file__).resolve().parent / "migrations"


def connect(path):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(path, timeout=15)
    con.row_factory = sqlite3.Row
    con.execute("PRAGMA journal_mode=WAL")
    con.execute("PRAGMA foreign_keys=ON")
    con.execute("PRAGMA busy_timeout=15000")
    con.execute("PRAGMA synchronous=NORMAL")
    return con


def get_db():
    if "db" not in g:
        g.db = connect(current_app.config["DATABASE"])
    return g.db


def close_db(_exc=None):
    con = g.pop("db", None)
    if con is not None:
        con.close()


def _rebalance_r27(con):
    try:
        from .prizes import rebalance
    except ImportError:
        return  # optional gamification module omitted in public showcase
    rebalance.run(con)


# Python-шаги данных: (после какого SQL-файла, имя записи в schema_version, функция). Идемпотентны; записываются,
# когда отработали. Сбой шага не отмечается — при следующем запуске миграций он повторяется.
PY_STEPS = (
    ("052_prizes.sql", "052_prizes.py:rebalance-r27", _rebalance_r27),
)


def migrate(path):
    """Применяет новые файлы миграций по порядку, затем Python-шаги данных. Возвращает список применённых."""
    con = connect(path)
    try:
        con.execute("CREATE TABLE IF NOT EXISTS schema_version (name TEXT PRIMARY KEY, at TEXT DEFAULT (datetime('now')))")
        done = {r[0] for r in con.execute("SELECT name FROM schema_version")}
        applied = []
        for f in sorted(MIGRATIONS.glob("*.sql")):
            if f.name in done:
                continue
            sql = f.read_text(encoding="utf-8")
            con.executescript("BEGIN;\n" + sql + f"\nINSERT INTO schema_version(name) VALUES ('{f.name}');\nCOMMIT;")
            applied.append(f.name)
            done.add(f.name)
        for after, name, fn in PY_STEPS:
            if name in done or after not in done:
                continue
            fn(con)
            con.execute("INSERT INTO schema_version(name) VALUES (?)", (name,))
            con.commit()
            applied.append(name)
            done.add(name)
        return applied
    finally:
        con.close()


def log_event(kind, user_id=None, **data):
    """Журнал. Если в нём одна только эта запись, а база занята — пропускаем: журнал не должен ломать страницу."""
    db = get_db()
    alone = not db.in_transaction
    try:
        db.execute("INSERT INTO events(user_id, kind, data) VALUES (?,?,?)",
                   (user_id, kind, json.dumps(data, ensure_ascii=False)))
        db.commit()
    except sqlite3.OperationalError:
        if not alone:
            raise
        db.rollback()

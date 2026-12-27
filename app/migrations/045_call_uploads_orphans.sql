-- r15-fix1 (m6): запись звонка, у которой комната не совпала ни с одним занятием, тоже сохраняется:
-- session_id может быть NULL (владелец увидит её в «Загруженная запись из звонка» и привяжет вручную).
-- SQLite не умеет снять NOT NULL на месте, поэтому таблица пересоздаётся с теми же колонками.
-- s3_key уникален: повтор того же ключа (два одновременных вебхука) не создаёт вторую строку — это гарантирует база.
CREATE TABLE call_uploads_new (
    id               INTEGER PRIMARY KEY AUTOINCREMENT,
    session_id       INTEGER REFERENCES group_sessions(id) ON DELETE CASCADE,
    user_id          INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    s3_key           TEXT NOT NULL,
    upload_id        TEXT NOT NULL,
    mime             TEXT NOT NULL,
    parts_json       TEXT NOT NULL DEFAULT '[]',
    bytes            INTEGER NOT NULL DEFAULT 0,
    status           TEXT NOT NULL DEFAULT 'open' CHECK (status IN ('open', 'finishing', 'done', 'aborted')),
    started_at       TEXT NOT NULL,
    claimed_at       TEXT,
    finished_at      TEXT,
    record_lesson_id INTEGER REFERENCES lessons(id) ON DELETE SET NULL,
    last_part_at     TEXT,
    salvage_tried_at TEXT
);
INSERT INTO call_uploads_new (id, session_id, user_id, s3_key, upload_id, mime, parts_json, bytes, status,
                              started_at, claimed_at, finished_at, record_lesson_id, last_part_at, salvage_tried_at)
    SELECT id, session_id, user_id, s3_key, upload_id, mime, parts_json, bytes, status,
           started_at, claimed_at, finished_at, record_lesson_id, last_part_at, salvage_tried_at FROM call_uploads;
DROP TABLE call_uploads;
ALTER TABLE call_uploads_new RENAME TO call_uploads;
CREATE INDEX IF NOT EXISTS call_uploads_status ON call_uploads(status, started_at);
CREATE INDEX IF NOT EXISTS call_uploads_session ON call_uploads(session_id);
CREATE UNIQUE INDEX IF NOT EXISTS call_uploads_s3key ON call_uploads(s3_key);

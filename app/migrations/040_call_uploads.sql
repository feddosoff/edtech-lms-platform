-- r14: запись звонка уходит в S3 по кускам (многочастная загрузка) прямо из браузера преподавателя.
-- status: open — идёт загрузка; finishing — запрос «готово» собирает файл (claim, см. callrec.claim);
-- done — файл собран и прикреплён (или ждёт ручной привязки, record_lesson_id NULL);
-- aborted — загрузка отменена (кнопка, сбой, зависшая открытая запись убрана tools/abort_stale_uploads.py).
-- started_at / finished_at — UTC, 'YYYY-MM-DD HH:MM:SS' (строки сравниваются правильно).
CREATE TABLE IF NOT EXISTS call_uploads (
    id               INTEGER PRIMARY KEY AUTOINCREMENT,
    session_id       INTEGER NOT NULL REFERENCES group_sessions(id) ON DELETE CASCADE,
    user_id          INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    s3_key           TEXT NOT NULL,
    upload_id        TEXT NOT NULL,
    mime             TEXT NOT NULL,
    parts_json       TEXT NOT NULL DEFAULT '[]',
    bytes            INTEGER NOT NULL DEFAULT 0,
    status           TEXT NOT NULL DEFAULT 'open' CHECK (status IN ('open', 'finishing', 'done', 'aborted')),
    started_at       TEXT NOT NULL,
    claimed_at       TEXT,              -- когда строка стала finishing (claim); зависшая сборка — по этому времени
    finished_at      TEXT,
    record_lesson_id INTEGER REFERENCES lessons(id) ON DELETE SET NULL
);
CREATE INDEX IF NOT EXISTS call_uploads_status ON call_uploads(status, started_at);
CREATE INDEX IF NOT EXISTS call_uploads_session ON call_uploads(session_id);

-- r16: материалы занятия (дата расписания): текст, файлы, видео, ссылки, урок курса.
-- audience: кому видно — всем группе ('all') или только дорожке 'base' / 'strong' (как у ученика в students.track).
-- Удаление занятия удаляет и его материалы (ON DELETE CASCADE); файлы и видео в хранилище остаются.
CREATE TABLE session_materials (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    session_id  INTEGER NOT NULL REFERENCES group_sessions(id) ON DELETE CASCADE,
    kind        TEXT NOT NULL CHECK (kind IN ('text', 'file', 'video', 'link', 'lesson')),
    title       TEXT NOT NULL DEFAULT '',
    body        TEXT NOT NULL DEFAULT '',
    file_id     INTEGER REFERENCES files(id) ON DELETE SET NULL,
    video_id    INTEGER REFERENCES videos(id) ON DELETE SET NULL,
    url         TEXT NOT NULL DEFAULT '',
    lesson_id   INTEGER REFERENCES lessons(id) ON DELETE SET NULL,
    audience    TEXT NOT NULL DEFAULT 'all' CHECK (audience IN ('all', 'strong', 'base')),
    pos         INTEGER NOT NULL DEFAULT 0,
    created_by  INTEGER REFERENCES users(id) ON DELETE SET NULL,
    created_at  TEXT NOT NULL DEFAULT (datetime('now'))
);
CREATE INDEX session_materials_session ON session_materials(session_id, pos);

-- Звонки calls-core: кто заходил в комнату занятия (вебхуки participant_joined / participant_left).
-- call_events — идемпотентность: повтор события с тем же id не пишет presence второй раз.
CREATE TABLE IF NOT EXISTS call_events (
    event_id   TEXT PRIMARY KEY,
    created_at TEXT NOT NULL,          -- время события по Москве, 'YYYY-MM-DD HH:MM'
    kind       TEXT NOT NULL
);
-- call_presence — по одной строке на пару (занятие, ученик/преподаватель).
CREATE TABLE IF NOT EXISTS call_presence (
    session_id      INTEGER NOT NULL REFERENCES group_sessions(id) ON DELETE CASCADE,
    user_id         INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    first_joined_at TEXT NOT NULL,     -- 'YYYY-MM-DD HH:MM' по Москве, ставится один раз
    last_left_at    TEXT,              -- 'YYYY-MM-DD HH:MM' по Москве
    joins           INTEGER NOT NULL DEFAULT 0,
    PRIMARY KEY (session_id, user_id)
);

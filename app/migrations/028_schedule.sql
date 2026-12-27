-- Расписание занятий групп. Время — местное московское, текст 'YYYY-MM-DD HH:MM' (не UTC, как остальные таблицы).
CREATE TABLE group_sessions (
  id         INTEGER PRIMARY KEY,
  group_id   INTEGER NOT NULL REFERENCES groups(id) ON DELETE CASCADE,
  starts_at  TEXT NOT NULL,                    -- 'YYYY-MM-DD HH:MM' по Москве
  minutes    INTEGER NOT NULL DEFAULT 90,
  title      TEXT NOT NULL DEFAULT '',
  topic      TEXT NOT NULL DEFAULT '',
  call_url   TEXT,                             -- ссылка на видеозвонок (пока вписывается вручную)
  notes      TEXT NOT NULL DEFAULT '',
  canceled   INTEGER NOT NULL DEFAULT 0,
  series_id  INTEGER,                          -- общий номер у занятий одной серии
  created_at TEXT NOT NULL DEFAULT (datetime('now'))
);
CREATE INDEX group_sessions_group ON group_sessions(group_id, starts_at);
CREATE INDEX group_sessions_series ON group_sessions(series_id, starts_at);

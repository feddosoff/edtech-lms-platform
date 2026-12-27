-- Записи занятий и посещаемость.
-- records: запись занятия группы = урок в курсе «Записи занятий» (видео + таймкоды + файлы), привязанный к пункту плана.
-- att_taken: по этому занятию я отметил, кто был — у остальных пропуск (запись встаёт им в личный план).
CREATE TABLE records (
  id         INTEGER PRIMARY KEY,
  group_id   INTEGER NOT NULL REFERENCES groups(id) ON DELETE CASCADE,
  item_key   TEXT NOT NULL,
  item_date  TEXT NOT NULL,
  item_title TEXT NOT NULL DEFAULT '',
  lesson_id  INTEGER NOT NULL REFERENCES lessons(id) ON DELETE CASCADE,
  created_at TEXT NOT NULL DEFAULT (datetime('now')),
  UNIQUE (group_id, item_key)
);
CREATE TABLE att_taken (
  group_id   INTEGER NOT NULL REFERENCES groups(id) ON DELETE CASCADE,
  item_key   TEXT NOT NULL,
  item_date  TEXT NOT NULL,
  item_title TEXT NOT NULL DEFAULT '',
  at         TEXT NOT NULL DEFAULT (datetime('now')),
  PRIMARY KEY (group_id, item_key)
);

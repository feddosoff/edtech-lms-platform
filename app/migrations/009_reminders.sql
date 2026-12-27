-- Уже отправленные напоминания (чтобы при нескольких процессах сайта не уходило дважды).
CREATE TABLE reminders (
  user_id  INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  key      TEXT NOT NULL,                 -- 'slot:YYYY-MM-DD HH:MM'
  at       TEXT NOT NULL DEFAULT (datetime('now')),
  PRIMARY KEY (user_id, key)
);

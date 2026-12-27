-- r20: попытки мгновенных упражнений урока (Экспедиция) — каждая проверка идёт в статистику, не только сданное ДЗ.
-- first=1 — первая попытка ученика по этому шагу; gave_up=1 — «сдался»; backfill=1 — восстановлено по истории ДЗ.
CREATE TABLE lesson_tries (
  id       INTEGER PRIMARY KEY,
  user_id  INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  step_id  INTEGER NOT NULL REFERENCES steps(id) ON DELETE CASCADE,
  lesson_id INTEGER NOT NULL,
  ok       INTEGER NOT NULL,
  first    INTEGER NOT NULL DEFAULT 0,
  gave_up  INTEGER NOT NULL DEFAULT 0,
  backfill INTEGER NOT NULL DEFAULT 0,
  answer   TEXT NOT NULL DEFAULT '{}',
  at       TEXT NOT NULL DEFAULT (datetime('now'))
);
CREATE INDEX lesson_tries_user_step ON lesson_tries (user_id, step_id);
CREATE INDEX lesson_tries_user_at ON lesson_tries (user_id, at);

-- Попытки в тренажёре: каждая проверка ответа. В статистику идёт только первая попытка по задаче (first=1).
CREATE TABLE trainer_tries (
  id       INTEGER PRIMARY KEY,
  user_id  INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  task_id  INTEGER NOT NULL REFERENCES tasks(id) ON DELETE CASCADE,
  given    TEXT NOT NULL DEFAULT '',
  ok       INTEGER,                       -- 1/0; NULL — развёрнутая (смотрел решение)
  first    INTEGER NOT NULL DEFAULT 0,
  at       TEXT NOT NULL DEFAULT (datetime('now'))
);
CREATE INDEX trainer_tries_user ON trainer_tries(user_id, task_id);
CREATE INDEX trainer_tries_task ON trainer_tries(task_id);

-- Вторая часть (r9_E1): ответ и фото решения на одну развёрнутую задачу — в уроке и в тренажёре.
-- Каждая отправка — новая попытка (история не стирается). Проверка — общая очередь ДЗ (check_queue).
-- status: submitted — ждёт преподавателя; self — покупатель курса сам ставит баллы; checked — есть баллы.
CREATE TABLE part2_attempts (
  id           INTEGER PRIMARY KEY,
  user_id      INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  src          TEXT NOT NULL CHECK (src IN ('lesson','trainer')),
  ref          INTEGER NOT NULL,                 -- lesson: steps.id; trainer: tasks.id
  lesson_id    INTEGER REFERENCES lessons(id) ON DELETE CASCADE,
  try_id       INTEGER REFERENCES trainer_tries(id) ON DELETE SET NULL,
  answer       TEXT NOT NULL DEFAULT '',
  files        TEXT NOT NULL DEFAULT '[]',       -- JSON: id из files, до 5
  status       TEXT NOT NULL DEFAULT 'submitted' CHECK (status IN ('submitted','self','checked')),
  max_pts      INTEGER NOT NULL DEFAULT 1,
  pts          INTEGER,
  comment      TEXT NOT NULL DEFAULT '',
  checked_by   INTEGER REFERENCES users(id) ON DELETE SET NULL,
  submitted_at TEXT NOT NULL DEFAULT (datetime('now')),
  checked_at   TEXT
);
CREATE INDEX part2_user_ref ON part2_attempts(user_id, src, ref);
CREATE INDEX part2_status ON part2_attempts(status, submitted_at);

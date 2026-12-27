-- Модуль C для уроков курса: сдача ДЗ (упражнения урока) и проверка.
-- ДЗ урока = все шаги kind='exercise' этого урока; сдаётся целиком одной кнопкой.
CREATE TABLE hw_submissions (
  id           INTEGER PRIMARY KEY,
  lesson_id    INTEGER NOT NULL REFERENCES lessons(id) ON DELETE CASCADE,
  student_id   INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  status       TEXT NOT NULL DEFAULT 'draft' CHECK (status IN ('draft','submitted','checked','returned')),
  submitted_at TEXT,
  checked_at   TEXT,
  checked_by   INTEGER REFERENCES users(id) ON DELETE SET NULL,
  score        INTEGER,
  comment      TEXT NOT NULL DEFAULT '',
  dm           TEXT NOT NULL DEFAULT '[]',   -- JSON: номера упражнений, отмеченных «в личку»
  UNIQUE (lesson_id, student_id)
);
CREATE INDEX hw_submissions_queue ON hw_submissions(status, submitted_at);
CREATE TABLE hw_answers (
  submission_id INTEGER NOT NULL REFERENCES hw_submissions(id) ON DELETE CASCADE,
  step_id       INTEGER NOT NULL REFERENCES steps(id) ON DELETE CASCADE,
  text          TEXT NOT NULL DEFAULT '',
  files         TEXT NOT NULL DEFAULT '[]',  -- JSON: [files.id, …]
  pts           INTEGER,
  PRIMARY KEY (submission_id, step_id)
);
CREATE TABLE hw_guides (                     -- скрипт проверки урока: правила, шаблоны комментариев, темы
  lesson_id    INTEGER PRIMARY KEY REFERENCES lessons(id) ON DELETE CASCADE,
  data         TEXT NOT NULL DEFAULT '{}',
  updated_at   TEXT NOT NULL DEFAULT (datetime('now'))
);

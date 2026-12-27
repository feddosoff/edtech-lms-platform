-- «Старт» нового ученика (о себе, входной тест) и личный маршрут по тесту.
CREATE TABLE start_state (
  user_id     INTEGER PRIMARY KEY REFERENCES users(id) ON DELETE CASCADE,
  about       TEXT NOT NULL DEFAULT '{}',  -- JSON: cls, goal, gopt, gw, sl (сетка «д-ч»), hw, tz, ts
  test        TEXT NOT NULL DEFAULT '{}',  -- JSON: a (ответы), ph (фото: draft/q21/q22 → files.id), g (оценки 3/21/22), man, sub
  rt          TEXT NOT NULL DEFAULT '{}',  -- JSON: sev {n: small|sys}, x {q13, q22, late}, excl [lesson_id] — правки маршрута
  app_skip    INTEGER NOT NULL DEFAULT 0,  -- шаг «Приложение» пропущен
  updated_at  TEXT NOT NULL DEFAULT (datetime('now'))
);
-- Выданный маршрут: математика (упражнения или урок предобучения целиком) и пропущенные темы — две очереди.
CREATE TABLE route_items (
  id          INTEGER PRIMARY KEY,
  student_id  INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  pos         INTEGER NOT NULL DEFAULT 0,
  kind        TEXT NOT NULL CHECK (kind IN ('math','catch')),
  lesson_id   INTEGER REFERENCES lessons(id) ON DELETE SET NULL,
  ex          TEXT,                        -- JSON [steps.id] — только эти упражнения; NULL — урок целиком
  title       TEXT NOT NULL DEFAULT '',
  why         TEXT NOT NULL DEFAULT '',
  deadline    TEXT,
  opens_from  TEXT,
  hours       REAL,
  status      TEXT NOT NULL DEFAULT 'locked' CHECK (status IN ('open','locked','sent','ok','low')),
  src         TEXT NOT NULL DEFAULT 'test', -- test | catch | 70 (урок целиком после < 70 %)
  pct         INTEGER,
  created_at  TEXT NOT NULL DEFAULT (datetime('now')),
  done_at     TEXT
);
CREATE INDEX route_items_student ON route_items(student_id, pos);
CREATE INDEX route_items_lesson ON route_items(lesson_id, student_id);

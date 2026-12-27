-- Пробники: вариант (PDF) + ключ (PDF → разобранный JSON), онлайн-сдача: часть 1 проверяется сама, часть 2 — фото.
CREATE TABLE mocks (
  id         INTEGER PRIMARY KEY,
  no         INTEGER,                              -- номер пробника → балл в y.p[no-1]
  title      TEXT NOT NULL DEFAULT '',
  pdf        INTEGER REFERENCES files(id),         -- вариант, цветной
  pdf_bw     INTEGER REFERENCES files(id),         -- вариант, ч/б (по желанию)
  key_pdf    INTEGER REFERENCES files(id),
  key        TEXT NOT NULL DEFAULT '{}',           -- {"p1": [{no, ans, pts, rule, hint}], "p2": [{no, max, ans, text}]}
  groups     TEXT NOT NULL DEFAULT '[]',
  day        TEXT,                                 -- дата в плане групп
  status     TEXT NOT NULL DEFAULT 'draft',        -- draft | open
  planned    TEXT NOT NULL DEFAULT '[]',           -- группы, в план которых уже вписан
  created_at TEXT NOT NULL DEFAULT (datetime('now'))
);
CREATE TABLE mock_attempts (
  id           INTEGER PRIMARY KEY,
  mock_id      INTEGER NOT NULL REFERENCES mocks(id) ON DELETE CASCADE,
  user_id      INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  answers      TEXT NOT NULL DEFAULT '{}',         -- {"1": "−2", …}
  files        TEXT NOT NULL DEFAULT '[]',         -- фото бланка №2
  p1           TEXT NOT NULL DEFAULT '{}',         -- {"1": 1, …}
  p2           TEXT NOT NULL DEFAULT '{}',         -- {"21": 3, …}
  comment      TEXT NOT NULL DEFAULT '',
  status       TEXT NOT NULL DEFAULT 'draft',      -- draft | submitted | checked
  primary_pts  INTEGER,
  test_pts     INTEGER,
  submitted_at TEXT,
  checked_at   TEXT,
  checked_by   INTEGER REFERENCES users(id),
  UNIQUE (mock_id, user_id)
);

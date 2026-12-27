-- Заявки со всех каналов и учёт оплат за занятия (057). Видит и ведёт только преподаватель.
CREATE TABLE leads (
  id         INTEGER PRIMARY KEY,
  source     TEXT NOT NULL CHECK (source IN ('avito','tg','bot','course','other')),
  ext        TEXT UNIQUE,                    -- ключ канала: 'avito:<чат>', 'bot:<код>', 'course:<ученик>'; вручную — NULL
  name       TEXT NOT NULL DEFAULT '',
  contact    TEXT NOT NULL DEFAULT '',       -- телефон или ник, записанный вручную
  link       TEXT NOT NULL DEFAULT '',       -- ссылка на чат Авито
  exam       TEXT NOT NULL DEFAULT '' CHECK (exam IN ('','oge','ege')),
  note       TEXT NOT NULL DEFAULT '',
  status     TEXT NOT NULL DEFAULT 'new' CHECK (status IN ('new','talk','trial','won','lost')),
  next_on    TEXT,                           -- когда вернуться к разговору, 'YYYY-MM-DD'
  user_id    INTEGER REFERENCES users(id) ON DELETE SET NULL,
  created_at TEXT NOT NULL DEFAULT (datetime('now')),
  updated_at TEXT NOT NULL DEFAULT (datetime('now'))
);
CREATE INDEX leads_status ON leads(status, created_at);

CREATE TABLE lesson_payments (
  id          INTEGER PRIMARY KEY,
  user_id     INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  kind        TEXT NOT NULL CHECK (kind IN ('month','pack','single')),   -- месяц / абонемент / разовое занятие
  amount      INTEGER NOT NULL CHECK (amount > 0),
  paid_on     TEXT NOT NULL,                 -- дата оплаты
  period_from TEXT,                          -- у разового занятия периода нет
  period_to   TEXT,
  method      TEXT NOT NULL DEFAULT '',
  note        TEXT NOT NULL DEFAULT '',
  by_user     INTEGER REFERENCES users(id) ON DELETE SET NULL,
  created_at  TEXT NOT NULL DEFAULT (datetime('now')),
  voided_at   TEXT                           -- ошибочная отметка: не удаляется, но не считается
);
CREATE INDEX lesson_payments_user ON lesson_payments(user_id, period_to);

CREATE TABLE pay_profile (                   -- настройки оплаты ученика; строки нет — обычная цена группы
  user_id  INTEGER PRIMARY KEY REFERENCES users(id) ON DELETE CASCADE,
  price    INTEGER,
  skip     INTEGER NOT NULL DEFAULT 0        -- 1 — оплату не ведём (бесплатно и т. п.)
);

-- Кто уже занимался до появления учёта, платит как раньше: в учёт не попадает, пока преподаватель не включит его в карточке.
INSERT INTO pay_profile(user_id, skip) SELECT id, 1 FROM users WHERE role='student' AND plan<>'course';

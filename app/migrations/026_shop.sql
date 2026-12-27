-- Магазин: курсы в записи, заказы через Продамус, срок доступа покупателей.
-- Пустые заготовки products/orders из 001 (в коде не использовались) заменяем рабочими.
DROP TABLE orders;
DROP TABLE products;

ALTER TABLE users ADD COLUMN plan TEXT NOT NULL DEFAULT '';   -- '' / 'personal' — ученик занятий, 'course' — покупатель курса

CREATE TABLE products (
  code       TEXT PRIMARY KEY,
  exam       TEXT NOT NULL CHECK (exam IN ('oge','ege')),
  title      TEXT NOT NULL,
  price_rub  INTEGER NOT NULL CHECK (price_rub > 0),
  months     INTEGER NOT NULL DEFAULT 12,
  active     INTEGER NOT NULL DEFAULT 1
);
INSERT INTO products(code, exam, title, price_rub, months) VALUES
  ('oge-course', 'oge', 'Курс ОГЭ по математике в записи', 5900, 12),
  ('ege-course', 'ege', 'Курс ЕГЭ по математике (профиль) в записи', 5900, 12);

CREATE TABLE orders (
  id             INTEGER PRIMARY KEY,
  code           TEXT NOT NULL UNIQUE,          -- случайный код для ссылки /pay/done/<code>
  product        TEXT NOT NULL REFERENCES products(code),
  status         TEXT NOT NULL DEFAULT 'new' CHECK (status IN ('new','paid','canceled','denied')),
  amount         INTEGER NOT NULL,
  phone          TEXT NOT NULL,
  email          TEXT NOT NULL DEFAULT '',
  consent_at     TEXT NOT NULL,                 -- оферта и политика ПД приняты
  marketing      INTEGER NOT NULL DEFAULT 0,    -- отдельное необязательное согласие на рассылки
  created_at     TEXT NOT NULL DEFAULT (datetime('now')),
  paid_at        TEXT,
  pay_order_id   TEXT,                          -- номер заказа в Продамусе
  user_id        INTEGER REFERENCES users(id),  -- при создании: вошедший покупатель (продление); при оплате: созданный ученик
  link_issued_at TEXT,                          -- когда показали ссылку для входа (один раз)
  raw_last       TEXT NOT NULL DEFAULT ''       -- последнее уведомление без телефона и e-mail
);

CREATE TABLE entitlements (
  id         INTEGER PRIMARY KEY,
  user_id    INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  product    TEXT NOT NULL REFERENCES products(code),
  starts_at  TEXT NOT NULL,
  expires_at TEXT NOT NULL,
  order_id   INTEGER REFERENCES orders(id)      -- NULL — продлено вручную
);
CREATE UNIQUE INDEX entitlements_order ON entitlements(order_id) WHERE order_id IS NOT NULL;
CREATE INDEX entitlements_user ON entitlements(user_id, expires_at);

-- r27: призы за монеты (каталог владельца, заявки, подарки за обновление) и аудит пересчёта монет.
-- Монеты не покупаются и не выводятся деньгами: за монеты — призы из каталога, выдача вручную, предел в рублях в год.
-- Пересчёт уже набранных монет и подарки выполняет Python-шаг app/prizes/rebalance.py (запускается после этой
-- миграции из db.migrate, один раз; повтор ничего не меняет).

CREATE TABLE prize_items (
  id          INTEGER PRIMARY KEY,
  game        TEXT NOT NULL CHECK (game IN ('cs2','dota2','valorant')),
  title       TEXT NOT NULL,
  caption     TEXT NOT NULL DEFAULT '',
  coins       INTEGER NOT NULL CHECK (coins > 0),      -- цена в монетах (списывается за обычную заявку)
  rub         INTEGER NOT NULL CHECK (rub > 0),        -- цена в ₽: видна только владельцу, идёт в предел года
  file_id     INTEGER REFERENCES files(id) ON DELETE SET NULL,
  active      INTEGER NOT NULL DEFAULT 0,               -- 0 — выключен (удаления нет)
  pos         INTEGER NOT NULL DEFAULT 0,
  created_at  TEXT NOT NULL DEFAULT (datetime('now')),
  updated_at  TEXT NOT NULL DEFAULT (datetime('now'))
);
CREATE INDEX prize_items_order ON prize_items(active, pos, id);

-- Подарок за обновление: один на ученика и учебный год, без списания монет (тратится на приз до coins).
CREATE TABLE prize_vouchers (
  id          INTEGER PRIMARY KEY,
  user_id     INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  kind        TEXT NOT NULL,                            -- 'gift'
  coins       INTEGER NOT NULL,                         -- цена приза, до которой подарок действует
  year        INTEGER NOT NULL,                         -- учебный год, начало 1 сентября (МСК)
  created_at  TEXT NOT NULL DEFAULT (datetime('now')),
  UNIQUE (user_id, kind)
);

CREATE TABLE prize_requests (
  id          INTEGER PRIMARY KEY,
  user_id     INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  item_id     INTEGER NOT NULL REFERENCES prize_items(id),
  year        INTEGER NOT NULL,
  title       TEXT NOT NULL,                            -- снимок названия на момент заявки
  game        TEXT NOT NULL,
  coins       INTEGER NOT NULL DEFAULT 0,               -- списано монет (0 — подарок)
  rub         INTEGER NOT NULL,                         -- цена в ₽ на момент заявки
  contact     TEXT NOT NULL,                            -- ссылка обмена Steam или Riot ID
  region      TEXT NOT NULL DEFAULT '',                 -- регион Valorant
  voucher_id  INTEGER REFERENCES prize_vouchers(id),
  status      TEXT NOT NULL DEFAULT 'pending' CHECK (status IN ('pending','given','refused')),
  reason      TEXT NOT NULL DEFAULT '',                 -- причина отказа
  created_at  TEXT NOT NULL DEFAULT (datetime('now')),
  decided_at  TEXT,
  decided_by  INTEGER REFERENCES users(id) ON DELETE SET NULL
);
-- одна открытая заявка на один приз у ученика (вторая вкладка получит ошибку, а не дубль)
CREATE UNIQUE INDEX prize_requests_open ON prize_requests(user_id, item_id) WHERE status = 'pending';
-- один подарок — одна заявка (не отказанная)
CREATE UNIQUE INDEX prize_requests_voucher ON prize_requests(voucher_id) WHERE voucher_id IS NOT NULL AND status <> 'refused';
CREATE INDEX prize_requests_queue ON prize_requests(status, created_at);
CREATE INDEX prize_requests_year ON prize_requests(user_id, year, status);

-- Аудит пересчёта: до и после на ученика (одна строка на ученика = повтор пересчёта ничего не меняет).
CREATE TABLE game_rebalance (
  user_id  INTEGER PRIMARY KEY REFERENCES users(id) ON DELETE CASCADE,
  was      INTEGER NOT NULL,
  now      INTEGER NOT NULL,
  at       TEXT NOT NULL DEFAULT (datetime('now'))
);

-- Настройки владельца (JSON в settings): призы выключены по умолчанию; предел ₽ в год; покупатели курса.
INSERT OR IGNORE INTO settings(key, value) VALUES
  ('prizes.enabled', 'false'),
  ('prizes.cap_rub', '1500'),
  ('prizes.course', 'false');

-- Начальный каталог: все выключены, без картинок. Владелец проверит цены и включит.
INSERT INTO prize_items(game, title, caption, coins, rub, active, pos) VALUES
  ('cs2', 'AK-47 | Uncharted', 'Скин CS2, около 100 ₽', 700, 100, 0, 10),
  ('cs2', 'AUG | Aristocrat', 'Скин CS2, около 100 ₽', 700, 100, 0, 11),
  ('cs2', 'AWP | Capillary', 'Скин CS2, около 100 ₽', 700, 100, 0, 12),
  ('cs2', 'Glock-18 | Candy Apple', 'Скин CS2, около 100 ₽', 700, 100, 0, 13),
  ('cs2', 'MAC-10 | Candy Apple', 'Скин CS2, около 100 ₽', 700, 100, 0, 14),
  ('cs2', 'Desert Eagle | Corinthian', 'Скин CS2, около 100 ₽', 700, 100, 0, 15),
  ('cs2', 'USP-S | PC-GRN', 'Скин CS2, около 100 ₽', 700, 100, 0, 16),
  ('dota2', 'Набор бессмертных на одного героя (до 100 ₽)', 'Dota 2, одного героя', 700, 100, 0, 20),
  ('valorant', '475 VP (код пополнения, регион как у аккаунта)', 'Пополнение Valorant', 3500, 500, 0, 30),
  ('cs2', 'AWP | Atheris', 'Скин CS2, до 1 200 ₽', 8000, 1200, 0, 40),
  ('cs2', 'AWP | PAW', 'Скин CS2, до 1 200 ₽', 8000, 1200, 0, 41),
  ('cs2', 'AK-47 | Ice Coaled', 'Скин CS2, до 1 200 ₽', 8000, 1200, 0, 42),
  ('cs2', 'AK-47 | Slate', 'Скин CS2, до 1 200 ₽', 8000, 1200, 0, 43),
  ('cs2', 'USP-S | Cortex', 'Скин CS2, до 1 200 ₽', 8000, 1200, 0, 44),
  ('cs2', 'Glock-18 | Water Elemental', 'Скин CS2, до 1 200 ₽', 8000, 1200, 0, 45),
  ('dota2', 'Полный набор бессмертных на популярного героя (до 1 200 ₽)', 'Dota 2, полный набор', 8000, 1200, 0, 50);

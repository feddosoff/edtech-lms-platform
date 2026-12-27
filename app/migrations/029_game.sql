-- Геймификация: кошелёк, журнал операций, инвентарь, профиль, мини-игры, история игр.

CREATE TABLE game_wallet (
  user_id     INTEGER PRIMARY KEY REFERENCES users(id) ON DELETE CASCADE,
  coins       INTEGER NOT NULL DEFAULT 0 CHECK (coins >= 0),
  xp          INTEGER NOT NULL DEFAULT 0 CHECK (xp >= 0)
);

CREATE TABLE game_ledger (
  id          INTEGER PRIMARY KEY,
  user_id     INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  delta       INTEGER NOT NULL,
  reason      TEXT NOT NULL,
  ref         TEXT,
  at          TEXT NOT NULL DEFAULT (datetime('now'))
);
CREATE UNIQUE INDEX game_ledger_ref ON game_ledger(user_id, ref) WHERE ref IS NOT NULL;

CREATE TABLE game_inventory (
  user_id     INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  item        TEXT NOT NULL,
  level       INTEGER NOT NULL DEFAULT 1,
  PRIMARY KEY (user_id, item)
);

CREATE TABLE game_profile (
  user_id     INTEGER PRIMARY KEY REFERENCES users(id) ON DELETE CASCADE,
  avatar      TEXT,
  frame       TEXT,
  title       TEXT,
  theme       TEXT,
  status      TEXT,
  boost_until TEXT
);

CREATE TABLE game_mini (
  token       TEXT PRIMARY KEY,
  user_id     INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  kind        TEXT NOT NULL,
  data        TEXT NOT NULL DEFAULT '{}',
  created_at  TEXT NOT NULL DEFAULT (datetime('now')),
  used_at     TEXT
);

CREATE TABLE game_plays (
  id          INTEGER PRIMARY KEY,
  user_id     INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  game        TEXT NOT NULL,
  bet         INTEGER NOT NULL DEFAULT 0,
  win         INTEGER NOT NULL DEFAULT 0,
  at          TEXT NOT NULL DEFAULT (datetime('now'))
);

-- Вход по телефону и PIN (031). phone хранится как +7XXXXXXXXXX.
ALTER TABLE users ADD COLUMN phone TEXT;
ALTER TABLE users ADD COLUMN pin_hash TEXT;
ALTER TABLE users ADD COLUMN pin_fails INTEGER NOT NULL DEFAULT 0;
ALTER TABLE users ADD COLUMN pin_locked_until TEXT;       -- UTC 'YYYY-MM-DD HH:MM:SS'
CREATE UNIQUE INDEX users_phone ON users(phone) WHERE phone IS NOT NULL;
-- неудачные попытки входа по IP (ограничение: 20 за 15 минут)
CREATE TABLE login_fails (
  ip TEXT NOT NULL,
  at TEXT NOT NULL DEFAULT (datetime('now'))
);
CREATE INDEX login_fails_ip ON login_fails(ip, at);

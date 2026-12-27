-- Вход в Android-приложение: одноразовый код (6 цифр, 10 минут) с сайта, где человек уже вошёл.
CREATE TABLE login_codes (
  code_hash  TEXT PRIMARY KEY,
  user_id    INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  expires_at TEXT NOT NULL
);

-- Ссылка для родителя: только чтение, без входа. Токен случайный, отзывается (revoked=1).
CREATE TABLE IF NOT EXISTS parent_links (
    id         INTEGER PRIMARY KEY,
    user_id    INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    token      TEXT NOT NULL UNIQUE,
    created_at TEXT NOT NULL DEFAULT (datetime('now')),
    revoked    INTEGER NOT NULL DEFAULT 0
);
CREATE INDEX IF NOT EXISTS parent_links_user ON parent_links(user_id);

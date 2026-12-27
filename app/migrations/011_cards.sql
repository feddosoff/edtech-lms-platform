-- Карточки (перенос сайта карточек с Apps Script): прогресс ученика и заданные мной темы.
CREATE TABLE cards_state (
  user_id    INTEGER PRIMARY KEY REFERENCES users(id) ON DELETE CASCADE,
  state      TEXT,                          -- JSON прогресса (формат старого сайта: c, log, stars, decks, set…)
  summary    TEXT,                          -- JSON сводки для меня: серия, выучено, ответов за 7 дней…
  topics     TEXT NOT NULL DEFAULT '[]',    -- JSON [код темы] — колода «Задано мной»
  updated_at TEXT
);

-- Задача дня: одна на всех в этот день (выбирается при первом запросе, я могу заменить).
CREATE TABLE daily_tasks (
  day      TEXT PRIMARY KEY,                 -- ГГГГ-ММ-ДД по Москве
  task_id  INTEGER NOT NULL REFERENCES tasks(id) ON DELETE CASCADE,
  set_by   INTEGER REFERENCES users(id)      -- NULL — выбрал сайт
);

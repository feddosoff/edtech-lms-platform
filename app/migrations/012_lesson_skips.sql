-- Блоки практики, которые группа не прошла: задачи ДЗ на эти блоки ученикам группы не показываются.
CREATE TABLE lesson_skips (
  lesson_id  INTEGER NOT NULL REFERENCES lessons(id) ON DELETE CASCADE,
  group_id   INTEGER NOT NULL REFERENCES groups(id) ON DELETE CASCADE,
  block      TEXT NOT NULL,
  created_at TEXT NOT NULL DEFAULT (datetime('now')),
  PRIMARY KEY (lesson_id, group_id, block)
);

-- База задач курса: одна запись на задачу, пакетом от скилла taskbase.py (zip: tasks.jsonl, img/, fig/).
ALTER TABLE tasks ADD COLUMN ext_id TEXT;
ALTER TABLE tasks ADD COLUMN pair TEXT;
ALTER TABLE tasks ADD COLUMN idea TEXT;
ALTER TABLE tasks ADD COLUMN level TEXT;
ALTER TABLE tasks ADD COLUMN simple INTEGER NOT NULL DEFAULT 0;
ALTER TABLE tasks ADD COLUMN solution TEXT;
ALTER TABLE tasks ADD COLUMN figure INTEGER REFERENCES files(id);
ALTER TABLE tasks ADD COLUMN image INTEGER REFERENCES files(id);
ALTER TABLE tasks ADD COLUMN authored INTEGER NOT NULL DEFAULT 0;
ALTER TABLE tasks ADD COLUMN errata TEXT;
ALTER TABLE tasks ADD COLUMN image_sha TEXT;     -- хэш картинки: повторный импорт не плодит файлы
ALTER TABLE tasks ADD COLUMN figure_sha TEXT;
ALTER TABLE tasks ADD COLUMN updated_at TEXT;
CREATE UNIQUE INDEX tasks_ext ON tasks(ext_id) WHERE ext_id IS NOT NULL;
CREATE INDEX tasks_topic ON tasks(topic, idea, level);

CREATE TABLE task_uses (                         -- где задача уже стоит в материалах курса
  task_id  INTEGER NOT NULL REFERENCES tasks(id) ON DELETE CASCADE,
  place    TEXT NOT NULL,
  used_on  TEXT NOT NULL DEFAULT '',
  PRIMARY KEY (task_id, place, used_on)
);

CREATE TABLE ideas (                             -- реестр идей сложных задач
  name      TEXT PRIMARY KEY,
  key_line  TEXT NOT NULL DEFAULT '',
  ege_nos   TEXT NOT NULL DEFAULT '[]',
  topics    TEXT NOT NULL DEFAULT '[]',
  priority  INTEGER NOT NULL DEFAULT 0
);

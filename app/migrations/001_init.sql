-- Рывок Физика — начальная схема. Все таблицы из SPEC.md (раздел 4 и 6а).
-- Время храним в UTC как текст ISO-8601 ('YYYY-MM-DD HH:MM:SS'), даты — 'YYYY-MM-DD'.
-- Поле exam ('ege' | 'oge' | …) — направление; его настройки лежат в таблице exams, а не в коде.

CREATE TABLE exams (
  code        TEXT PRIMARY KEY,            -- 'ege', 'oge'
  title       TEXT NOT NULL,
  settings    TEXT NOT NULL DEFAULT '{}'   -- JSON: число номеров, части, правила баллов, шкала
);
INSERT INTO exams(code, title, settings) VALUES
  ('ege', 'ЕГЭ по физике', '{"n_tasks": 26, "part2_from": 21}'),
  ('oge', 'ОГЭ по физике', '{}');

-- ---------- люди ----------
CREATE TABLE users (
  id          INTEGER PRIMARY KEY,
  role        TEXT NOT NULL CHECK (role IN ('student','curator','owner')),
  name        TEXT NOT NULL,
  token_hash  TEXT UNIQUE,                 -- sha256 личной ссылки; сама ссылка в базе не хранится
  sv          INTEGER NOT NULL DEFAULT 1,  -- версия сессии: новая ссылка = выход на всех устройствах
  email       TEXT UNIQUE,
  tg_chat     TEXT,
  tz          INTEGER NOT NULL DEFAULT 0,  -- смещение от МСК в часах, как в текущем сайте
  exam        TEXT NOT NULL DEFAULT 'ege' REFERENCES exams(code),
  active      INTEGER NOT NULL DEFAULT 1,
  legacy_id   TEXT UNIQUE,                 -- id из листа db старого сайта (для переноса)
  created_at  TEXT NOT NULL DEFAULT (datetime('now')),
  last_seen   TEXT
);

CREATE TABLE groups (
  id          INTEGER PRIMARY KEY,
  name        TEXT NOT NULL UNIQUE,
  exam        TEXT NOT NULL DEFAULT 'ege' REFERENCES exams(code),
  starts_on   TEXT,
  archived    INTEGER NOT NULL DEFAULT 0,
  created_at  TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE students (
  user_id     INTEGER PRIMARY KEY REFERENCES users(id) ON DELETE CASCADE,
  group_id    INTEGER REFERENCES groups(id) ON DELETE SET NULL,
  curator_id  INTEGER REFERENCES users(id) ON DELETE SET NULL,
  goal        INTEGER NOT NULL DEFAULT 0,  -- целевой балл
  tariff      TEXT NOT NULL DEFAULT 'full' CHECK (tariff IN ('full','lite')),
  grade       INTEGER,                     -- 10 / 11 / 9
  sex         TEXT NOT NULL DEFAULT 'm' CHECK (sex IN ('m','f')),
  days        TEXT NOT NULL DEFAULT '{}',  -- JSON: свободные часы по дням недели
  start_open  INTEGER NOT NULL DEFAULT 1,  -- показывать «Старт»
  data        TEXT NOT NULL DEFAULT '{}'   -- JSON: прочее из старого сайта (core_, достижения…)
);

-- ---------- планы и чеклисты (модуль A) ----------
CREATE TABLE plans (
  id          INTEGER PRIMARY KEY,
  group_id    INTEGER REFERENCES groups(id) ON DELETE CASCADE,
  student_id  INTEGER REFERENCES users(id) ON DELETE CASCADE,
  text        TEXT NOT NULL DEFAULT '',    -- синтаксис планов из текущего сайта
  settings    TEXT NOT NULL DEFAULT '{}',
  updated_at  TEXT NOT NULL DEFAULT (datetime('now')),
  CHECK ((group_id IS NULL) <> (student_id IS NULL))
);
CREATE UNIQUE INDEX plans_group ON plans(group_id) WHERE group_id IS NOT NULL;
CREATE UNIQUE INDEX plans_student ON plans(student_id) WHERE student_id IS NOT NULL;

CREATE TABLE checks (
  student_id  INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  item_key    TEXT NOT NULL,
  kind        TEXT NOT NULL,               -- 'plan' | 'month' | 'year' | …
  value       TEXT NOT NULL DEFAULT '1',
  at          TEXT NOT NULL DEFAULT (datetime('now')),
  PRIMARY KEY (student_id, kind, item_key)
);

CREATE TABLE settings (                    -- шаблоны, программа, прочие ключ → JSON
  key         TEXT PRIMARY KEY,
  value       TEXT NOT NULL,
  updated_at  TEXT NOT NULL DEFAULT (datetime('now'))
);

-- ---------- курс (модуль B) ----------
CREATE TABLE courses (
  id          INTEGER PRIMARY KEY,
  title       TEXT NOT NULL,
  exam        TEXT NOT NULL DEFAULT 'ege' REFERENCES exams(code),
  kind        TEXT NOT NULL DEFAULT 'group' CHECK (kind IN ('group','self')), -- self = видеокурс без куратора
  published   INTEGER NOT NULL DEFAULT 0,
  created_at  TEXT NOT NULL DEFAULT (datetime('now'))
);
CREATE TABLE modules (
  id          INTEGER PRIMARY KEY,
  course_id   INTEGER NOT NULL REFERENCES courses(id) ON DELETE CASCADE,
  title       TEXT NOT NULL,
  pos         INTEGER NOT NULL DEFAULT 0
);
CREATE TABLE lessons (
  id          INTEGER PRIMARY KEY,
  module_id   INTEGER NOT NULL REFERENCES modules(id) ON DELETE CASCADE,
  title       TEXT NOT NULL,
  topic       TEXT,                        -- код темы программы (Ф01…)
  pos         INTEGER NOT NULL DEFAULT 0
);
CREATE TABLE steps (
  id          INTEGER PRIMARY KEY,
  lesson_id   INTEGER NOT NULL REFERENCES lessons(id) ON DELETE CASCADE,
  kind        TEXT NOT NULL CHECK (kind IN ('video','text','file','exercise','hw','record')),
  title       TEXT NOT NULL DEFAULT '',
  body        TEXT NOT NULL DEFAULT '{}',  -- JSON по типу шага
  video_id    INTEGER REFERENCES videos(id),
  set_id      INTEGER REFERENCES sets(id),
  pos         INTEGER NOT NULL DEFAULT 0
);
CREATE TABLE access (                      -- правила открытия урока
  id          INTEGER PRIMARY KEY,
  lesson_id   INTEGER NOT NULL REFERENCES lessons(id) ON DELETE CASCADE,
  rule        TEXT NOT NULL CHECK (rule IN ('all','group_date','route','after_check')),
  group_id    INTEGER REFERENCES groups(id) ON DELETE CASCADE,
  opens_on    TEXT,
  params      TEXT NOT NULL DEFAULT '{}'
);
CREATE TABLE progress (                    -- место в видео, пройденные шаги
  student_id  INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  step_id     INTEGER NOT NULL REFERENCES steps(id) ON DELETE CASCADE,
  pos_sec     INTEGER NOT NULL DEFAULT 0,
  done        INTEGER NOT NULL DEFAULT 0,
  updated_at  TEXT NOT NULL DEFAULT (datetime('now')),
  PRIMARY KEY (student_id, step_id)
);

-- ---------- доступ через зачисления, продукты, заказы (6а) ----------
CREATE TABLE enrollments (
  id          INTEGER PRIMARY KEY,
  user_id     INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  course_id   INTEGER NOT NULL REFERENCES courses(id) ON DELETE CASCADE,
  date_from   TEXT NOT NULL DEFAULT (date('now')),
  date_to     TEXT,
  source      TEXT NOT NULL CHECK (source IN ('group','purchase','gift')),
  order_id    INTEGER REFERENCES orders(id)
);
CREATE INDEX enrollments_user ON enrollments(user_id);
CREATE TABLE products (
  id          INTEGER PRIMARY KEY,
  title       TEXT NOT NULL,
  price       INTEGER NOT NULL DEFAULT 0,  -- в копейках
  grants      TEXT NOT NULL DEFAULT '[]',  -- JSON: [course_id, …]
  duration_days INTEGER,
  active      INTEGER NOT NULL DEFAULT 1
);
CREATE TABLE orders (
  id          INTEGER PRIMARY KEY,
  user_id     INTEGER REFERENCES users(id) ON DELETE SET NULL,
  product_id  INTEGER NOT NULL REFERENCES products(id),
  amount      INTEGER NOT NULL,
  status      TEXT NOT NULL DEFAULT 'new' CHECK (status IN ('new','paid','cancelled','refunded')),
  provider    TEXT,
  provider_ref TEXT,
  created_at  TEXT NOT NULL DEFAULT (datetime('now')),
  paid_at     TEXT
);

-- ---------- видео и файлы ----------
CREATE TABLE videos (
  id          INTEGER PRIMARY KEY,
  provider    TEXT NOT NULL DEFAULT 'yandex',
  provider_id TEXT,
  title       TEXT NOT NULL DEFAULT '',
  duration    INTEGER,
  status      TEXT NOT NULL DEFAULT 'new',
  created_at  TEXT NOT NULL DEFAULT (datetime('now'))
);
CREATE TABLE files (
  id          INTEGER PRIMARY KEY,
  owner_id    INTEGER REFERENCES users(id) ON DELETE SET NULL,
  storage_key TEXT NOT NULL,
  name        TEXT NOT NULL,
  mime        TEXT,
  size        INTEGER,
  created_at  TEXT NOT NULL DEFAULT (datetime('now'))
);

-- ---------- банк задач, подборки, попытки (модуль D — папка app/trainer, Claude-2) ----------
CREATE TABLE tasks (
  id          INTEGER PRIMARY KEY,
  exam        TEXT NOT NULL DEFAULT 'ege' REFERENCES exams(code),
  ege_no      INTEGER,                     -- номер в варианте
  topic       TEXT,                        -- Ф01…
  body        TEXT NOT NULL DEFAULT '',
  answer      TEXT,
  kind        TEXT NOT NULL DEFAULT 'number',
  max_pts     INTEGER NOT NULL DEFAULT 1,
  criteria    TEXT,
  difficulty  INTEGER,
  source      TEXT,
  code        TEXT UNIQUE,                 -- 'Ф05-0123' — для массовой привязки видео
  video_id    INTEGER REFERENCES videos(id),
  video_marks TEXT NOT NULL DEFAULT '[]',  -- JSON: таймкоды по пунктам решения
  created_at  TEXT NOT NULL DEFAULT (datetime('now'))
);
CREATE INDEX tasks_no ON tasks(exam, ege_no);
CREATE TABLE sets (
  id          INTEGER PRIMARY KEY,
  kind        TEXT NOT NULL CHECK (kind IN ('practice','variant','hw')),
  exam        TEXT NOT NULL DEFAULT 'ege' REFERENCES exams(code),
  title       TEXT NOT NULL DEFAULT '',
  task_ids    TEXT NOT NULL DEFAULT '[]',
  settings    TEXT NOT NULL DEFAULT '{}'
);
CREATE TABLE attempts (
  id          INTEGER PRIMARY KEY,
  student_id  INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  set_id      INTEGER NOT NULL REFERENCES sets(id) ON DELETE CASCADE,
  started     TEXT NOT NULL DEFAULT (datetime('now')),
  finished    TEXT,
  score       INTEGER
);
CREATE TABLE answers (
  attempt_id  INTEGER NOT NULL REFERENCES attempts(id) ON DELETE CASCADE,
  task_id     INTEGER NOT NULL REFERENCES tasks(id),
  value       TEXT,
  pts         INTEGER,
  files       TEXT NOT NULL DEFAULT '[]',
  checked_by  INTEGER REFERENCES users(id),
  comment     TEXT,
  PRIMARY KEY (attempt_id, task_id)
);

-- ---------- общение и журнал ----------
CREATE TABLE messages (
  id          INTEGER PRIMARY KEY,
  student_id  INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  author_id   INTEGER REFERENCES users(id) ON DELETE SET NULL,
  context     TEXT,
  text        TEXT NOT NULL,
  created_at  TEXT NOT NULL DEFAULT (datetime('now')),
  seen_at     TEXT
);
CREATE TABLE feedback (
  id          INTEGER PRIMARY KEY,
  user_id     INTEGER REFERENCES users(id) ON DELETE SET NULL,
  kind        TEXT NOT NULL DEFAULT 'survey',
  data        TEXT NOT NULL DEFAULT '{}',
  created_at  TEXT NOT NULL DEFAULT (datetime('now'))
);
CREATE TABLE events (
  id          INTEGER PRIMARY KEY,
  user_id     INTEGER,
  kind        TEXT NOT NULL,
  data        TEXT NOT NULL DEFAULT '{}',
  at          TEXT NOT NULL DEFAULT (datetime('now'))
);
CREATE INDEX events_at ON events(at);

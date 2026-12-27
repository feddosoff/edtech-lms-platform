-- Параллельные индивы: преподаватель ведёт несколько отдельных звонков одновременно, у каждого ученика своя комната и доска.
-- Одно занятие (parallel_sessions) — несколько мест (parallel_seats), по одному на ученика. Время — московское, 'YYYY-MM-DD HH:MM'.
CREATE TABLE parallel_sessions (
  id         INTEGER PRIMARY KEY,
  starts_at  TEXT NOT NULL,
  minutes    INTEGER NOT NULL DEFAULT 60,
  title      TEXT NOT NULL DEFAULT '',          -- видно ученикам
  canceled   INTEGER NOT NULL DEFAULT 0,
  created_by INTEGER REFERENCES users(id) ON DELETE SET NULL,
  created_at TEXT NOT NULL DEFAULT (datetime('now'))
);
CREATE INDEX parallel_sessions_start ON parallel_sessions(starts_at);
-- active=0 — ученика убрали из занятия: места он не видит, доска остаётся на случай возврата.
-- rev — счётчик изменений доски: клиент спрашивает «что изменилось после rev».
CREATE TABLE parallel_seats (
  id              INTEGER PRIMARY KEY,
  session_id      INTEGER NOT NULL REFERENCES parallel_sessions(id) ON DELETE CASCADE,
  student_id      INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  active          INTEGER NOT NULL DEFAULT 1,
  rev             INTEGER NOT NULL DEFAULT 0,
  first_joined_at TEXT,                         -- посещаемость из вебхука звонков, по Москве
  last_left_at    TEXT,
  joins           INTEGER NOT NULL DEFAULT 0,
  UNIQUE (session_id, student_id)
);
CREATE INDEX parallel_seats_student ON parallel_seats(student_id, active);
-- Доска: одна строка — один штрих, надпись или картинка. Удалённые остаются с deleted=1 (для отмены и для синхронизации).
CREATE TABLE parallel_board (
  id       INTEGER PRIMARY KEY,                 -- порядок рисования
  seat_id  INTEGER NOT NULL REFERENCES parallel_seats(id) ON DELETE CASCADE,
  item_key TEXT NOT NULL,                       -- придумывает браузер; повторная отправка не создаёт вторую строку
  rev      INTEGER NOT NULL,
  page     INTEGER NOT NULL DEFAULT 1,
  kind     TEXT NOT NULL CHECK (kind IN ('s', 't', 'i')),
  data     TEXT NOT NULL,
  file_id  INTEGER REFERENCES files(id) ON DELETE SET NULL,
  user_id  INTEGER REFERENCES users(id) ON DELETE SET NULL,
  deleted  INTEGER NOT NULL DEFAULT 0,
  UNIQUE (seat_id, item_key)
);
CREATE INDEX parallel_board_rev ON parallel_board(seat_id, rev);

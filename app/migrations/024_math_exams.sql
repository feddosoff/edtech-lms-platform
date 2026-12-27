-- Математика: направления ОГЭ и ЕГЭ (профиль), экзамен по умолчанию, экзамен пробника, задача дня по экзаменам.
-- Цифры: ТЗ §1.1 (по памяти модели, СВЕРИТЬ С ФИПИ по демоверсии 2027).
UPDATE exams SET title = 'ОГЭ по математике', settings = '{"short": "ОГЭ", "n_tasks": 25, "part2_from": 20, "max_primary": 31, "pts": "1-19:1, 20-25:2", "result": "mark", "marks": [[0, 2], [8, 3], [15, 4], [22, 5]], "duration_min": 235, "date": "2027-05-25", "goal_opts": [["3", 3], ["4", 4], ["5", 5]], "sprav": "", "blanks": false}' WHERE code = 'oge';
UPDATE exams SET title = 'ЕГЭ по математике (профиль)', settings = '{"short": "ЕГЭ", "n_tasks": 19, "part2_from": 13, "max_primary": 32, "pts": "1-12:1, 13:2, 14:3, 15:2, 16:2, 17:3, 18:4, 19:4", "result": "test", "scale": [0, 6, 11, 17, 22, 27, 34, 40, 46, 52, 58, 64, 70, 72, 74, 76, 78, 80, 82, 84, 86, 88, 90, 92, 94, 95, 96, 97, 98, 99, 100, 100, 100], "duration_min": 235, "date": "2027-06-01", "goal_opts": [["до 60", 60], ["60–70", 70], ["70–80", 80], ["80–90", 90], ["90+", 100]], "sprav": "", "blanks": true}' WHERE code = 'ege';

INSERT OR REPLACE INTO settings(key, value) VALUES ('exam.default', '"oge"');

ALTER TABLE mocks ADD COLUMN exam TEXT NOT NULL DEFAULT 'ege';

CREATE TABLE daily_tasks_new (
  day      TEXT NOT NULL,                    -- ГГГГ-ММ-ДД по Москве
  exam     TEXT NOT NULL DEFAULT 'ege',
  task_id  INTEGER NOT NULL REFERENCES tasks(id) ON DELETE CASCADE,
  set_by   INTEGER REFERENCES users(id),     -- NULL — выбрал сайт
  PRIMARY KEY (day, exam)
);
INSERT INTO daily_tasks_new(day, exam, task_id, set_by)
  SELECT d.day, COALESCE((SELECT t.exam FROM tasks t WHERE t.id = d.task_id), 'ege'), d.task_id, d.set_by FROM daily_tasks d;
DROP TABLE daily_tasks;
ALTER TABLE daily_tasks_new RENAME TO daily_tasks;

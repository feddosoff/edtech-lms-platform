-- r11 P1: общая комната звонка для нескольких занятий (воскресные пробники ЕГЭ) и номера для тренажёра у разбора/пробника.
-- room_key: если задан, комната звонка fy-<room_key> общая для всех занятий с этим ключом (иначе fy-s<id>).
-- trainer_nos: внутренние номера заданий (tasks.ege_no) через запятую, «Задачи в тренажёре: №…».
ALTER TABLE group_sessions ADD COLUMN room_key TEXT;
ALTER TABLE group_sessions ADD COLUMN trainer_nos TEXT;
CREATE INDEX group_sessions_room_key ON group_sessions(room_key);

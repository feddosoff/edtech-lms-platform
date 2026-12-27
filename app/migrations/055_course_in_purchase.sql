-- Покупка курса открывает не все опубликованные курсы экзамена, а только те, что входят в покупку (in_purchase=1).
-- «Записи занятий» — системный курс записей групп (app/plan/records.py): покупателю он не продаётся.
-- Доступ групп (course_groups, access) и сотрудников от этого признака не зависит.
ALTER TABLE courses ADD COLUMN in_purchase INTEGER NOT NULL DEFAULT 1;
UPDATE courses SET in_purchase=0 WHERE title='Записи занятий' AND kind='group';

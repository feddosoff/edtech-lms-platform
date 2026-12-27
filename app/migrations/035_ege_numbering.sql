-- Нумерация ЕГЭ профиль по ФИПИ 2027 (решение владельца, run 009): модули 7–12 на один номер меньше.
-- Меняются только заголовки модулей курса ЕГЭ, которые точно равны старому виду (полная строка, не номер).
-- Номера задач (tasks.ege_no) НЕ меняются: это внутренний ключ (сетка ученика, импорт банка), на экране номер
-- переводит app/exams.py:shown_no. Каждое правило сравнивает со СТАРЫМ полным заголовком, поэтому порядок строк
-- не важен: 7→6, 8→7 и т. д. не накладываются. Повторный запуск ничего не меняет (старых заголовков уже нет).
UPDATE modules SET title = 'ЕГЭ профиль №6. Простейшие уравнения'
 WHERE title = 'ЕГЭ профиль №7. Простейшие уравнения' AND course_id IN (SELECT id FROM courses WHERE exam = 'ege');
UPDATE modules SET title = 'ЕГЭ профиль №7. Значение выражения'
 WHERE title = 'ЕГЭ профиль №8. Значение выражения' AND course_id IN (SELECT id FROM courses WHERE exam = 'ege');
UPDATE modules SET title = 'ЕГЭ профиль №8. Производная и первообразная'
 WHERE title = 'ЕГЭ профиль №9. Производная и первообразная' AND course_id IN (SELECT id FROM courses WHERE exam = 'ege');
UPDATE modules SET title = 'ЕГЭ профиль №9. Задачи с прикладным содержанием'
 WHERE title = 'ЕГЭ профиль №10. Задачи с прикладным содержанием' AND course_id IN (SELECT id FROM courses WHERE exam = 'ege');
UPDATE modules SET title = 'ЕГЭ профиль №10. Текстовые задачи'
 WHERE title = 'ЕГЭ профиль №11. Текстовые задачи' AND course_id IN (SELECT id FROM courses WHERE exam = 'ege');
UPDATE modules SET title = 'ЕГЭ профиль №11. Функции и графики'
 WHERE title = 'ЕГЭ профиль №12. Функции и графики' AND course_id IN (SELECT id FROM courses WHERE exam = 'ege');

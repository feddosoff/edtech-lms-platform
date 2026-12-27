-- Ключ импорта уроков пула: повторный запуск tools/import_course.py обновляет строки по src, а не плодит новые.
-- Ручные строки (src IS NULL) импорт не трогает.
ALTER TABLE courses ADD COLUMN src TEXT;
ALTER TABLE modules ADD COLUMN src TEXT;
ALTER TABLE lessons ADD COLUMN src TEXT;
ALTER TABLE steps   ADD COLUMN src TEXT;
CREATE UNIQUE INDEX courses_src ON courses(src) WHERE src IS NOT NULL;
CREATE UNIQUE INDEX modules_src ON modules(src) WHERE src IS NOT NULL;
CREATE UNIQUE INDEX lessons_src ON lessons(src) WHERE src IS NOT NULL;
CREATE UNIQUE INDEX steps_src   ON steps(src)   WHERE src IS NOT NULL;

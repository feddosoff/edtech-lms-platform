-- r15: записи занятий — несколько частей, спасение зависших загрузок, доступ по группам.
-- last_part_at (UTC, 'YYYY-MM-DD HH:MM:SS'): время старта и каждого запроса адреса части; по нему видно, жива ли загрузка.
ALTER TABLE call_uploads ADD COLUMN last_part_at TEXT;
UPDATE call_uploads SET last_part_at = started_at WHERE last_part_at IS NULL;
-- Запись занятия открывается только группам, к которым она привязана (раньше — правило 'all': видели все группы).
INSERT INTO access(lesson_id, rule, group_id, opens_on, params)
  SELECT DISTINCT r.lesson_id, 'group_date', r.group_id, NULL, '{}' FROM records r
  WHERE NOT EXISTS (SELECT 1 FROM access a WHERE a.lesson_id = r.lesson_id AND a.rule = 'group_date' AND a.group_id = r.group_id);
DELETE FROM access WHERE rule = 'all' AND lesson_id IN (SELECT lesson_id FROM records);

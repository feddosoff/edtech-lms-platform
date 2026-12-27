-- Курс, открытый группе: видят все её ученики, включая тех, кто придёт в группу позже.
CREATE TABLE course_groups (
  course_id  INTEGER NOT NULL REFERENCES courses(id) ON DELETE CASCADE,
  group_id   INTEGER NOT NULL REFERENCES groups(id) ON DELETE CASCADE,
  added_at   TEXT NOT NULL DEFAULT (datetime('now')),
  PRIMARY KEY (course_id, group_id)
);
-- группы, которых уже зачисляли кнопкой, переносим в новую таблицу
INSERT OR IGNORE INTO course_groups(course_id, group_id)
  SELECT DISTINCT e.course_id, s.group_id FROM enrollments e JOIN students s ON s.user_id=e.user_id
  WHERE e.source='group' AND s.group_id IS NOT NULL;
-- старые «групповые» зачисления больше не нужны: доступ теперь идёт через группу
DELETE FROM enrollments WHERE source='group';

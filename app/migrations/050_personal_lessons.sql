-- r22: персональные задания от учителя — урок выдан конкретному ученику, даже если его группе урок не открыт.
-- Строка = одна выдача; повторная выдача того же урока тому же ученику не создаёт вторую строку.
CREATE TABLE personal_lessons (
  id          INTEGER PRIMARY KEY,
  student_id  INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  lesson_id   INTEGER NOT NULL REFERENCES lessons(id) ON DELETE CASCADE,
  assigned_by INTEGER REFERENCES users(id) ON DELETE SET NULL,
  note        TEXT NOT NULL DEFAULT '',
  created_at  TEXT NOT NULL DEFAULT (datetime('now')),
  UNIQUE(student_id, lesson_id)
);
CREATE INDEX personal_lessons_student ON personal_lessons (student_id);

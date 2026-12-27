-- Связь занятий расписания с уроками курса и отметка о проведении (п. 7а).
ALTER TABLE group_sessions ADD COLUMN lesson_id INTEGER REFERENCES lessons(id) ON DELETE SET NULL;
ALTER TABLE group_sessions ADD COLUMN conducted INTEGER NOT NULL DEFAULT 0;
CREATE INDEX group_sessions_lesson ON group_sessions(lesson_id);

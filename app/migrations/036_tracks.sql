-- Две дорожки: «база» и «сильные» (r9_D1). Колонка group_sessions.lesson_id остаётся и равна первому уроку базы.
ALTER TABLE students ADD COLUMN track TEXT NOT NULL DEFAULT 'base' CHECK (track IN ('base','strong'));
ALTER TABLE group_sessions ADD COLUMN strong_title TEXT NOT NULL DEFAULT '';
ALTER TABLE group_sessions ADD COLUMN kind TEXT NOT NULL DEFAULT 'lesson' CHECK (kind IN ('lesson','mock','review','holiday'));
CREATE TABLE session_lessons (
    session_id INTEGER NOT NULL REFERENCES group_sessions(id) ON DELETE CASCADE,
    lesson_id  INTEGER NOT NULL REFERENCES lessons(id) ON DELETE CASCADE,
    track      TEXT NOT NULL DEFAULT 'base' CHECK (track IN ('base','strong')),
    pos        INTEGER NOT NULL DEFAULT 0,
    PRIMARY KEY (session_id, lesson_id, track)
);
CREATE INDEX session_lessons_lesson ON session_lessons(lesson_id);
INSERT INTO session_lessons(session_id, lesson_id, track, pos)
    SELECT id, lesson_id, 'base', 0 FROM group_sessions
    WHERE lesson_id IS NOT NULL AND lesson_id IN (SELECT id FROM lessons);   -- висячий lesson_id (урок удалён) пропускаем

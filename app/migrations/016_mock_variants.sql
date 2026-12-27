-- Варианты из базы задач: пробник может состоять из задач базы (tasks) вместо PDF; личный вариант ученика — user_id.
ALTER TABLE mocks ADD COLUMN tasks TEXT NOT NULL DEFAULT '[]';
ALTER TABLE mocks ADD COLUMN user_id INTEGER REFERENCES users(id) ON DELETE CASCADE;

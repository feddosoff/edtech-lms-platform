-- Экскурсия по платформе пройдена (шаг «Старта»).
ALTER TABLE start_state ADD COLUMN tour INTEGER NOT NULL DEFAULT 0;

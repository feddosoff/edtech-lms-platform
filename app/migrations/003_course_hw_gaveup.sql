-- Ученик может отметить упражнение «Не получилось решить»: оно считается закрытым для сдачи ДЗ,
-- а проверяющий видит пометку и пишет в личку.
ALTER TABLE hw_answers ADD COLUMN gave_up INTEGER NOT NULL DEFAULT 0;

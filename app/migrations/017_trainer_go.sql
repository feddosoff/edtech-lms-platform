-- Тренажёр по одной задаче: «не знаю», фото решения развёрнутой задачи; пометки скилла о проверке текста и ответа.
ALTER TABLE tasks ADD COLUMN text_ok INTEGER NOT NULL DEFAULT 1;    -- 0 — текст распознан, не сверен: показываем картинку
ALTER TABLE tasks ADD COLUMN answer_ok INTEGER NOT NULL DEFAULT 1;  -- 0 — ответ не сверен
ALTER TABLE tasks ADD COLUMN subtopic TEXT;
ALTER TABLE trainer_tries ADD COLUMN giveup INTEGER NOT NULL DEFAULT 0;
ALTER TABLE trainer_tries ADD COLUMN file INTEGER REFERENCES files(id);

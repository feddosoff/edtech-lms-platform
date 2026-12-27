-- Ответы на упражнения с автопроверкой: значения по полям (мантисса, степень, число, единицы).
ALTER TABLE hw_answers ADD COLUMN fields TEXT NOT NULL DEFAULT '{}';

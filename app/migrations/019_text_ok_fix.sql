-- Разовая правка: задачи загружены до появления пометок скилла. В пакете у всех задач с картинкой условия
-- текст и ответ не сверены — показываем картинку, пока следующий пакет не пришлёт точные пометки.
UPDATE tasks SET text_ok=0, answer_ok=0 WHERE ext_id IS NOT NULL AND image IS NOT NULL AND pack_at IS NULL;

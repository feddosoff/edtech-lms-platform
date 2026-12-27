-- Настоящие пробники из задач банка: real=1 — оценка / тестовый балл и балл в y.p (как у PDF-пробника);
-- тренировочный вариант (tasks без real) не пишет y.p. item_key — ключ tools/make_mocks.py (повтор не плодит дубли).
ALTER TABLE mocks ADD COLUMN real INTEGER NOT NULL DEFAULT 0;
ALTER TABLE mocks ADD COLUMN item_key TEXT;
CREATE UNIQUE INDEX mocks_item_key ON mocks(item_key) WHERE item_key IS NOT NULL;

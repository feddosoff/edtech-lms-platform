-- r25 B: домашнее задание урока («Экспедиция») отдельно от заданий урока.
-- steps.hw = 1 — задача домашнего задания урока; 0 — задача самого урока (с теорией).
-- hw_submissions.scope: NULL — обычная сдача; 'all' — сдано до разделения, покрывает все прежние упражнения.
ALTER TABLE steps ADD COLUMN hw INTEGER NOT NULL DEFAULT 0;
ALTER TABLE hw_submissions ADD COLUMN scope TEXT;

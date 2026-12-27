-- Переписка: метка для перенесённых со старого сайта сообщений и индекс для ленты.
ALTER TABLE messages ADD COLUMN legacy_id TEXT;
CREATE INDEX messages_thread ON messages(student_id, id);
CREATE INDEX messages_unseen ON messages(seen_at);

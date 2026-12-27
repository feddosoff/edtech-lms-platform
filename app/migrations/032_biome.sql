-- Экспедиция: биом и легенда региона (модуля). NULL = по умолчанию по позиции модуля.
ALTER TABLE modules ADD COLUMN biome TEXT;
ALTER TABLE modules ADD COLUMN legend TEXT;

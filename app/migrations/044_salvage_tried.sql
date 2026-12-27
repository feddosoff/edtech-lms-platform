-- r15-fix1: спасение зависших загрузок берёт строки по давности последней попытки (salvage_tried_at),
-- чтобы строки, которые всё время падают, не загораживали новые.
ALTER TABLE call_uploads ADD COLUMN salvage_tried_at TEXT;

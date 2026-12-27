-- r27: встроенные картинки стартового каталога (файлы в app/prizes/static/seed/).
-- Показ: загруженная картинка (file_id) → встроенная (seed_img) → заглушка. NULL — встроенной нет.
ALTER TABLE prize_items ADD COLUMN seed_img TEXT;

UPDATE prize_items SET seed_img='ak-47-uncharted.webp' WHERE title='AK-47 | Uncharted';
UPDATE prize_items SET seed_img='aug-aristocrat.webp' WHERE title='AUG | Aristocrat';
UPDATE prize_items SET seed_img='awp-capillary.webp' WHERE title='AWP | Capillary';
UPDATE prize_items SET seed_img='glock-18-candy-apple.webp' WHERE title='Glock-18 | Candy Apple';
UPDATE prize_items SET seed_img='mac-10-candy-apple.webp' WHERE title='MAC-10 | Candy Apple';
UPDATE prize_items SET seed_img='desert-eagle-corinthian.webp' WHERE title='Desert Eagle | Corinthian';
UPDATE prize_items SET seed_img='usp-s-pc-grn.webp' WHERE title='USP-S | PC-GRN';
UPDATE prize_items SET seed_img='dota2.webp' WHERE title='Набор бессмертных на одного героя (до 100 ₽)';
UPDATE prize_items SET seed_img='valorant-vp.webp' WHERE title='475 VP (код пополнения, регион как у аккаунта)';
UPDATE prize_items SET seed_img='awp-atheris.webp' WHERE title='AWP | Atheris';
UPDATE prize_items SET seed_img='awp-paw.webp' WHERE title='AWP | PAW';
UPDATE prize_items SET seed_img='ak-47-ice-coaled.webp' WHERE title='AK-47 | Ice Coaled';
UPDATE prize_items SET seed_img='ak-47-slate.webp' WHERE title='AK-47 | Slate';
UPDATE prize_items SET seed_img='usp-s-cortex.webp' WHERE title='USP-S | Cortex';
UPDATE prize_items SET seed_img='glock-18-water-elemental.webp' WHERE title='Glock-18 | Water Elemental';
UPDATE prize_items SET seed_img='dota2.webp' WHERE title='Полный набор бессмертных на популярного героя (до 1 200 ₽)';

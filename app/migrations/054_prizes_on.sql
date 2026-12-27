-- r28: призы включены для учеников (как пишет настройка владельца: JSON true) и все позиции стартового каталога включены.
INSERT OR REPLACE INTO settings(key, value, updated_at) VALUES ('prizes.enabled', 'true', datetime('now'));
UPDATE prize_items SET active=1;

-- Рубли из стартового каталога не должны видеть ученики: убираем «₽» из подписей и названий. Каждая строка меняется
-- только если текст ещё точно совпадает со стартовым (правки владельца не перезаписываются). Цены (coins, rub) не трогаем.
UPDATE prize_items SET caption='Скин CS2' WHERE title='AK-47 | Uncharted' AND caption='Скин CS2, около 100 ₽';
UPDATE prize_items SET caption='Скин CS2' WHERE title='AUG | Aristocrat' AND caption='Скин CS2, около 100 ₽';
UPDATE prize_items SET caption='Скин CS2' WHERE title='AWP | Capillary' AND caption='Скин CS2, около 100 ₽';
UPDATE prize_items SET caption='Скин CS2' WHERE title='Glock-18 | Candy Apple' AND caption='Скин CS2, около 100 ₽';
UPDATE prize_items SET caption='Скин CS2' WHERE title='MAC-10 | Candy Apple' AND caption='Скин CS2, около 100 ₽';
UPDATE prize_items SET caption='Скин CS2' WHERE title='Desert Eagle | Corinthian' AND caption='Скин CS2, около 100 ₽';
UPDATE prize_items SET caption='Скин CS2' WHERE title='USP-S | PC-GRN' AND caption='Скин CS2, около 100 ₽';
UPDATE prize_items SET caption='Скин CS2' WHERE title='AWP | Atheris' AND caption='Скин CS2, до 1 200 ₽';
UPDATE prize_items SET caption='Скин CS2' WHERE title='AWP | PAW' AND caption='Скин CS2, до 1 200 ₽';
UPDATE prize_items SET caption='Скин CS2' WHERE title='AK-47 | Ice Coaled' AND caption='Скин CS2, до 1 200 ₽';
UPDATE prize_items SET caption='Скин CS2' WHERE title='AK-47 | Slate' AND caption='Скин CS2, до 1 200 ₽';
UPDATE prize_items SET caption='Скин CS2' WHERE title='USP-S | Cortex' AND caption='Скин CS2, до 1 200 ₽';
UPDATE prize_items SET caption='Скин CS2' WHERE title='Glock-18 | Water Elemental' AND caption='Скин CS2, до 1 200 ₽';
UPDATE prize_items SET title='Набор бессмертных на одного героя' WHERE title='Набор бессмертных на одного героя (до 100 ₽)' AND caption='Dota 2, одного героя';
UPDATE prize_items SET title='Полный набор бессмертных на популярного героя' WHERE title='Полный набор бессмертных на популярного героя (до 1 200 ₽)' AND caption='Dota 2, полный набор';

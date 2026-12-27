-- Ограничение числа заказов с одного адреса в час.
ALTER TABLE orders ADD COLUMN ip TEXT NOT NULL DEFAULT '';

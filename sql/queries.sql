-- ==============================================
-- VPc04. Работа с SQL через AI — шаблон запросов
-- Выполняйте блоки последовательно в DBeaver.
-- ==============================================

-- 0) Создание таблиц (если не созданы)
CREATE TABLE IF NOT EXISTS products (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    description TEXT,
    category TEXT,
    price REAL,
    sku TEXT UNIQUE
);

CREATE TABLE IF NOT EXISTS orders (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    product_id INTEGER,
    quantity INTEGER,
    order_date DATE,
    FOREIGN KEY (product_id) REFERENCES products(id)
);

-- 1) INSERT — 3 ручных вставки
INSERT INTO products (name, description, category, price, sku)
VALUES ('Яблоки «Семиренка»', 'Сочные зелёные яблоки', 'Продукты', 120.0, 'APL-' || CAST(ABS(RANDOM()) AS TEXT));

INSERT INTO products (name, description, category, price, sku)
VALUES ('Наушники OverEar X', 'Беспроводные, шумоподавление', 'Электроника', 5990.0, 'HDP-' || CAST(ABS(RANDOM()) AS TEXT));

INSERT INTO products (name, description, category, price, sku)
VALUES ('Книга: SQL за 24 часа', 'Практическое пособие', 'Книги', 890.0, 'BK-' || CAST(ABS(RANDOM()) AS TEXT));

-- Массовая вставка (используйте /code/seed.py).

-- 2) UPDATE — 3 осмысленных обновления (ОБЯЗАТЕЛЬНО С WHERE)
-- 2.1) Скидка 10% для категории Электроника
UPDATE products
SET price = ROUND(price * 0.9, 2)
WHERE category = 'Электроника';

-- 2.2) Повышение цены на 5% для книг дороже 500
UPDATE products
SET price = ROUND(price * 1.05, 2)
WHERE category = 'Книги' AND price > 500;

-- 2.3) Исправление описания для конкретного SKU
-- Подставьте реальный SKU из вашей таблицы:
-- SELECT sku FROM products LIMIT 5;
UPDATE products
SET description = 'Обновлённое описание товара'
WHERE sku = 'BK-REPLACE-ME';

-- 3) DELETE — безопасное удаление тестовых записей
DELETE FROM products
WHERE name LIKE 'Тестовый%';  -- Убедитесь, что это действительно тестовые данные

-- 4) SELECT + WHERE + ORDER BY + LIMIT — топ-N по цене
SELECT id, name, category, price
FROM products
WHERE price > 1000
ORDER BY price DESC
LIMIT 10;

-- 5) Агрегация с GROUP BY и HAVING
SELECT category, COUNT(*) AS cnt, ROUND(AVG(price),2) AS avg_price
FROM products
GROUP BY category
HAVING COUNT(*) > 5;

-- 6) LIKE / регистронезависимый поиск по артикулу (SKU)
-- Найти все SKU, начинающиеся на 'ABC' (без учета регистра)
SELECT id, name, sku
FROM products
WHERE UPPER(sku) LIKE 'ABC%';

-- 7) JOIN — сводная выборка заказов с названием товара
SELECT o.id AS order_id,
       p.name AS product_name,
       o.quantity,
       o.order_date
FROM orders o
JOIN products p ON p.id = o.product_id
ORDER BY o.order_date DESC;

-- 7.1) Сумма заказанных товаров по категориям
SELECT p.category,
       SUM(o.quantity) AS total_quantity
FROM orders o
JOIN products p ON p.id = o.product_id
GROUP BY p.category
ORDER BY total_quantity DESC;

-- 8) ПРИМЕЧАНИЕ ПО БЕЗОПАСНОСТИ (SQL-инъекции)
-- Демонстрация небезопасной конкатенации и безопасной параметризации — см. /code/unsafe_vs_safe.py

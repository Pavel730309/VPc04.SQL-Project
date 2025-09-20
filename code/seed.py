#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
seed.py — создаёт и заполняет учебную SQLite‑базу:
- products (≥100 шт) с уникальными SKU
- orders (тестовые заказы, ссылающиеся на products)
Все операции — параметризованные (безопасные) запросы.
"""
import os
import sqlite3
import random
import string
from datetime import datetime, timedelta

DB_PATH = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "learning.db"))

CATEGORIES = ["Электроника", "Книги", "Дом", "Продукты", "Одежда", "Игрушки", "Спорт"]
ADJ = ["Умный", "Портативный", "Стильный", "Классический", "Современный", "Компактный", "Премиум", "Бюджетный"]
NOUN = ["Телефон", "Чайник", "Пылесос", "Ноутбук", "Роутер", "Колонка", "Рюкзак", "Кружка", "Лампа", "Шлем", "Мяч", "Книга", "Плед", "Лопата"]

def ensure_schema(cur):
    cur.execute("""CREATE TABLE IF NOT EXISTS products (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        description TEXT,
        category TEXT,
        price REAL,
        sku TEXT UNIQUE
    );""")
    cur.execute("""CREATE TABLE IF NOT EXISTS orders (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        product_id INTEGER,
        quantity INTEGER,
        order_date DATE,
        FOREIGN KEY (product_id) REFERENCES products(id)
    );""")

def gen_sku(prefix="SKU"):
    rand = ''.join(random.choices(string.ascii_uppercase + string.digits, k=8))
    return f"{prefix}-{rand}"

def gen_product():
    category = random.choice(CATEGORIES)
    name = f"{random.choice(ADJ)} {random.choice(NOUN)}"
    description = f"{name} — отличное качество, категория: {category}."
    # Базовые вилки цен по категориям
    base_price = {
        "Электроника": (1500, 50000),
        "Книги": (300, 3000),
        "Дом": (200, 15000),
        "Продукты": (50, 1500),
        "Одежда": (500, 10000),
        "Игрушки": (200, 6000),
        "Спорт": (400, 20000),
    }[category]
    price = round(random.uniform(*base_price), 2)
    sku = gen_sku(prefix=category[:3].upper())
    return (name, description, category, price, sku)

def seed_products(cur, target_count=150):
    cur.execute("SELECT COUNT(*) FROM products;")
    existing = cur.fetchone()[0]
    to_add = max(0, target_count - existing)
    added = 0
    while added < to_add:
        name, description, category, price, sku = gen_product()
        try:
            cur.execute(
                "INSERT INTO products (name, description, category, price, sku) VALUES (?, ?, ?, ?, ?);",
                (name, description, category, price, sku),
            )
            added += 1
        except sqlite3.IntegrityError:
            # коллизия SKU — пробуем снова
            continue
    return added

def seed_orders(cur, max_orders=120):
    # Возьмём случайную подвыборку товаров
    cur.execute("SELECT id FROM products;")
    prod_ids = [row[0] for row in cur.fetchall()]
    if not prod_ids:
        return 0
    created = 0
    for _ in range(max_orders):
        pid = random.choice(prod_ids)
        qty = random.randint(1, 5)
        # случайная дата за последние 90 дней
        dt = datetime.now() - timedelta(days=random.randint(0, 90))
        order_date = dt.strftime("%Y-%m-%d")
        cur.execute(
            "INSERT INTO orders (product_id, quantity, order_date) VALUES (?, ?, ?);",
            (pid, qty, order_date),
        )
        created += 1
    return created

def main():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    with sqlite3.connect(DB_PATH) as conn:
        cur = conn.cursor()
        ensure_schema(cur)
        added = seed_products(cur, target_count=150)  # ≥100 товаров, по умолчанию 150
        created = seed_orders(cur, max_orders=120)
        conn.commit()
    print(f"✅ Готово. Добавлено товаров: {added}, создано заказов: {created}. БД: {DB_PATH}")

if __name__ == "__main__":
    main()

#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
unsafe_vs_safe.py — мини‑демо SQL‑инъекции.
Показывает разницу между небезопасной конкатенацией и безопасной параметризацией.
"""
import os, sqlite3

DB_PATH = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "learning.db"))

def demo():
    with sqlite3.connect(DB_PATH) as conn:
        cur = conn.cursor()
        cur.execute("CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, login TEXT, password TEXT);")
        cur.execute("DELETE FROM users;")
        cur.executemany("INSERT INTO users (id, login, password) VALUES (?, ?, ?);", [
            (1, "admin", "secret"),
            (2, "user", "qwerty"),
        ])
        conn.commit()

        print("=== Небезопасная конкатенация ===")
        user_input = "admin' OR 1=1; --"
        # ПЛОХО: строка прямо в запросе
        insecure_query = f"SELECT * FROM users WHERE login = '{user_input}'"
        try:
            cur.execute(insecure_query)  # в реальной СУБД это приведёт к проблемам/инъекции
            rows = cur.fetchall()
            print("Результат небезопасного запроса:", rows)
        except Exception as e:
            print("Ошибка (как и ожидалось):", e)

        print("\n=== Безопасная параметризация ===")
        secure_query = "SELECT * FROM users WHERE login = ?"
        cur.execute(secure_query, (user_input,))
        rows = cur.fetchall()
        print("Результат безопасного запроса:", rows)

if __name__ == "__main__":
    demo()

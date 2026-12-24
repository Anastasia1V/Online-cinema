"""Показывает гонку check-then-act и защиту уникальным индексом.

Используются две независимые PostgreSQL-сессии и временные учебные таблицы.
Рабочая логика подписок защищена блокировкой строки пользователя и
частичным уникальным индексом в основной таблице subscriptions.
"""

import os
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier

import psycopg


def connect():
    return psycopg.connect(
        host=os.environ.get("PGHOST", "localhost"),
        port=int(os.environ.get("PGPORT", "5432")),
        user=os.environ.get("PGUSER", "postgres"),
        password=os.environ.get("PGPASSWORD", "postgres"),
        dbname=os.environ.get("PGDATABASE", "cinema_big"),
    )


def create_demo_tables():
    with connect() as connection:
        connection.execute(
            """CREATE TABLE IF NOT EXISTS race_demo (
                demo_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
                user_id BIGINT NOT NULL,
                sub_state VARCHAR(20) NOT NULL
            )"""
        )
        connection.execute(
            """CREATE TABLE IF NOT EXISTS protected_demo (
                demo_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
                user_id BIGINT NOT NULL,
                sub_state VARCHAR(20) NOT NULL
            )"""
        )
        connection.execute(
            """CREATE UNIQUE INDEX IF NOT EXISTS
            protected_demo_one_active_per_user
            ON protected_demo(user_id)
            WHERE sub_state = 'active'"""
        )
        connection.execute(
            "TRUNCATE race_demo, protected_demo RESTART IDENTITY"
        )


def insert_without_protection(barrier):
    with connect() as connection:
        existing_count = connection.execute(
            "SELECT COUNT(*) FROM race_demo WHERE user_id = 1"
        ).fetchone()[0]
        barrier.wait()
        if existing_count == 0:
            connection.execute(
                "INSERT INTO race_demo (user_id, sub_state) "
                "VALUES (1, 'active')"
            )
            return "создана активная подписка"
        return "подписка уже есть"


def insert_with_index(barrier):
    try:
        with connect() as connection:
            barrier.wait()
            connection.execute(
                """INSERT INTO protected_demo (user_id, sub_state)
                VALUES (1, 'active')"""
            )
        return "создана активная подписка"
    except psycopg.errors.UniqueViolation:
        return "вторая активная подписка отклонена индексом"


def main():
    create_demo_tables()

    barrier = Barrier(2)
    with ThreadPoolExecutor(max_workers=2) as executor:
        results = list(
            executor.map(insert_without_protection, [barrier, barrier])
        )
    with connect() as connection:
        race_count = connection.execute(
            "SELECT COUNT(*) FROM race_demo WHERE user_id = 1"
        ).fetchone()[0]

    print("Без защиты:", results)
    print("Количество активных подписок после гонки:", race_count)

    barrier = Barrier(2)
    with ThreadPoolExecutor(max_workers=2) as executor:
        results = list(executor.map(insert_with_index, [barrier, barrier]))
    with connect() as connection:
        protected_count = connection.execute(
            "SELECT COUNT(*) FROM protected_demo WHERE user_id = 1"
        ).fetchone()[0]
        connection.execute("DROP TABLE race_demo")
        connection.execute("DROP TABLE protected_demo")

    print("С частичным уникальным индексом:", results)
    print("Количество активных подписок после защиты:", protected_count)

    if race_count != 2 or protected_count != 1:
        raise RuntimeError("Результат демонстрации отличается от ожидаемого.")


if __name__ == "__main__":
    main()

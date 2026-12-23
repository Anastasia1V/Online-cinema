"""Проверяет Alembic-миграции на отдельной временной базе.

Скрипт создаёт исходную схему, добавляет строки до миграции, обновляет
структуру и проверяет, что существующие данные сохранились.
"""

import os
import subprocess
import sys
from pathlib import Path

import psycopg
from psycopg import sql

ROOT = Path(__file__).resolve().parents[1]
TEST_DATABASE = "cinema_migration_test"


def admin_connection(database_name="postgres", autocommit=False):
    return psycopg.connect(
        host=os.environ.get("PGHOST", "db"),
        port=int(os.environ.get("PGPORT", "5432")),
        user=os.environ.get("PGUSER", "postgres"),
        password=os.environ.get("PGPASSWORD", "postgres"),
        dbname=database_name,
        autocommit=autocommit,
    )


def recreate_database():
    with admin_connection(autocommit=True) as connection:
        exists = connection.execute(
            "SELECT 1 FROM pg_database WHERE datname = %s",
            (TEST_DATABASE,),
        ).fetchone()
        if exists:
            connection.execute(
                sql.SQL("DROP DATABASE {} WITH (FORCE)").format(
                    sql.Identifier(TEST_DATABASE)
                )
            )
        connection.execute(
            sql.SQL("CREATE DATABASE {}").format(
                sql.Identifier(TEST_DATABASE)
            )
        )


def run_alembic():
    environment = os.environ.copy()
    environment["PGDATABASE"] = TEST_DATABASE
    subprocess.run(
        [
            sys.executable,
            "-m",
            "alembic",
            "-c",
            "migrations/alembic.ini",
            "upgrade",
            "head",
        ],
        cwd=ROOT,
        env=environment,
        check=True,
    )


def check_migration():
    with admin_connection(TEST_DATABASE) as connection:
        user_count = connection.execute(
            "SELECT COUNT(*) FROM users"
        ).fetchone()[0]
        profile_count = connection.execute(
            "SELECT COUNT(*) FROM profiles"
        ).fetchone()[0]
        subscriptions = connection.execute(
            """SELECT sub_state, cancel_reason
            FROM subscriptions ORDER BY subscription_id"""
        ).fetchall()
        version = connection.execute(
            "SELECT version_num FROM alembic_version"
        ).fetchone()[0]

        if user_count != 1 or profile_count != 1:
            raise AssertionError("Миграция изменила существующие строки.")
        if subscriptions[0][0] != "cancelled":
            raise AssertionError("Исходная подписка потеряна.")
        if not subscriptions[0][1]:
            raise AssertionError("Для отменённой подписки нет причины.")
        if version != "002_active_subscription_index":
            raise AssertionError("Не применена последняя миграция Alembic.")

        connection.execute(
            """INSERT INTO subscriptions
            (user_id, type_id, sub_start, sub_end, sub_state)
            VALUES (1, 1, CURRENT_DATE, CURRENT_DATE + 10, 'active')"""
        )
        try:
            connection.execute(
                """INSERT INTO subscriptions
                (user_id, type_id, sub_start, sub_end, sub_state)
                VALUES (1, 1, CURRENT_DATE, CURRENT_DATE + 20, 'active')"""
            )
        except psycopg.errors.UniqueViolation:
            connection.rollback()
        else:
            raise AssertionError(
                "Частичный уникальный индекс не запретил вторую активную подписку."
            )


def main():
    recreate_database()

    with admin_connection(TEST_DATABASE, autocommit=True) as connection:
        connection.execute(
            (ROOT / "database/schema.sql").read_text(encoding="utf-8"),
            prepare=False,
        )
        connection.execute(
            (ROOT / "database/initial_dictionaries.sql").read_text(
                encoding="utf-8"
            ),
            prepare=False,
        )
        connection.execute(
            """INSERT INTO users
            (user_name, user_email, password_hash, user_birthdate)
            VALUES ('migration_user', 'migration@example.test', 'hash',
                    '1990-01-01')"""
        )
        connection.execute(
            """INSERT INTO profiles (user_id, display_name)
            VALUES (1, 'Проверка миграции')"""
        )
        connection.execute(
            """INSERT INTO subscriptions
            (user_id, type_id, sub_start, sub_end, sub_state)
            VALUES (1, 1, CURRENT_DATE - 10, CURRENT_DATE - 1, 'cancelled')"""
        )

    run_alembic()
    check_migration()
    print("Alembic: строки сохранены, новые ограничения и индекс применены.")


if __name__ == "__main__":
    main()

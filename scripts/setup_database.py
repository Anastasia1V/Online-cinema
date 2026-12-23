"""Создаёт БД, применяет Alembic, наполняет её и настраивает права.

Примеры:
    python scripts/setup_database.py cinema_db small
    python scripts/setup_database.py cinema_big large --reset
    python scripts/setup_database.py cinema_test empty --reset
"""

import os
import subprocess
import sys
from pathlib import Path

import psycopg
from psycopg import sql
from sqlalchemy import URL

ROOT = Path(__file__).resolve().parents[1]


def run_sql_file(connection, relative_path):
    path = ROOT / relative_path
    query = path.read_text(encoding="utf-8")
    connection.execute(query, prepare=False)


def admin_connection(database_name="postgres", autocommit=False):
    return psycopg.connect(
        host=os.environ.get("PGHOST", "db"),
        port=int(os.environ.get("PGPORT", "5432")),
        user=os.environ.get("PGUSER", "postgres"),
        password=os.environ.get("PGPASSWORD", "postgres"),
        dbname=database_name,
        autocommit=autocommit,
    )


def database_exists(name):
    with admin_connection() as connection:
        result = connection.execute(
            "SELECT 1 FROM pg_database WHERE datname = %s",
            (name,),
        ).fetchone()
    return result is not None


def database_is_ready(name):
    if not database_exists(name):
        return False

    with admin_connection(name) as connection:
        row = connection.execute(
            """
            SELECT
                to_regclass('public.users') IS NOT NULL
                AND to_regclass('public.audit_log') IS NOT NULL
                AND to_regclass('public.alembic_version') IS NOT NULL
            """
        ).fetchone()
    return bool(row[0])


def create_database(name, reset=False):
    with admin_connection(autocommit=True) as connection:
        if reset and database_exists(name):
            connection.execute(
                sql.SQL("DROP DATABASE {} WITH (FORCE)").format(
                    sql.Identifier(name)
                )
            )
        if not database_exists(name):
            connection.execute(
                sql.SQL("CREATE DATABASE {}").format(sql.Identifier(name))
            )


def create_app_role():
    password = os.environ.get("APP_DB_PASSWORD")
    if not password:
        raise RuntimeError("Не задан APP_DB_PASSWORD.")

    with admin_connection(autocommit=True) as connection:
        exists = connection.execute(
            "SELECT 1 FROM pg_roles WHERE rolname = 'cinema_app'"
        ).fetchone()
        if exists is None:
            connection.execute("CREATE ROLE cinema_app LOGIN")
        connection.execute(
            sql.SQL(
                "ALTER ROLE cinema_app LOGIN NOSUPERUSER NOCREATEDB "
                "NOCREATEROLE NOINHERIT NOREPLICATION NOBYPASSRLS "
                "PASSWORD {}"
            ).format(sql.Literal(password))
        )


def run_alembic(database_name):
    env = os.environ.copy()
    env["PGDATABASE"] = database_name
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
        env=env,
        check=True,
    )


def seed_database(database_name, size):
    if size == "empty":
        return

    env = os.environ.copy()
    env["DATABASE_ADMIN_URL"] = URL.create(
        "postgresql",
        username=env.get("PGUSER", "postgres"),
        password=env.get("PGPASSWORD", "postgres"),
        host=env.get("PGHOST", "db"),
        port=int(env.get("PGPORT", "5432")),
        database=database_name,
    ).render_as_string(hide_password=False)
    subprocess.run(
        [
            sys.executable,
            "scripts/generate_data.py",
            "--size",
            size,
        ],
        cwd=ROOT,
        env=env,
        check=True,
    )


def install_database_objects(database_name, size):
    logic = "Server_logic_and_data_integrity"
    views = "SQL_and_analytical_functionality/views"

    with admin_connection(database_name, autocommit=True) as connection:
        run_sql_file(connection, "database/schema.sql")
        run_sql_file(connection, "database/initial_dictionaries.sql")

    run_alembic(database_name)

    with admin_connection(database_name, autocommit=True) as connection:
        run_sql_file(connection, f"{logic}/functions.sql")
        run_sql_file(connection, f"{views}/v_watch_history.sql")
        run_sql_file(connection, f"{views}/v_movie_statistics.sql")
        run_sql_file(connection, f"{views}/mv_monthly_revenue.sql")

    seed_database(database_name, size)

    with admin_connection(database_name, autocommit=True) as connection:
        run_sql_file(connection, f"{logic}/triggers.sql")
        create_app_role()
        run_sql_file(connection, f"{logic}/03_roles_and_permissions.sql")
        connection.execute("ANALYZE")
        connection.execute("SELECT refresh_monthly_revenue()")


def setup(name, size, reset=False):
    if size not in {"small", "large", "empty"}:
        raise ValueError("Размер данных должен быть small, large или empty.")

    if database_is_ready(name) and not reset:
        print(f"База {name} уже создана. Для пересоздания используйте --reset.")
        return

    create_database(name, reset=reset)
    install_database_objects(name, size)
    print(f"База {name} готова.")


if __name__ == "__main__":
    arguments = [value for value in sys.argv[1:] if value != "--reset"]
    database_name = arguments[0] if arguments else "cinema_db"
    data_size = arguments[1] if len(arguments) > 1 else "small"
    setup(database_name, data_size, "--reset" in sys.argv)

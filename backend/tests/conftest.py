"""Поднимает отдельную тестовую БД и подключает контрольный набор данных."""

import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
os.environ["APP_DB_NAME"] = "cinema_test"

import psycopg  # noqa: E402
import pytest  # noqa: E402

sys.path.insert(0, str(ROOT / "scripts"))
from setup_database import setup  # noqa: E402

sys.path.insert(0, str(ROOT / "backend"))
from app.security import hash_password  # noqa: E402

TEST_PASSWORD = os.environ.get("TEST_PASSWORD", "Test-password-2026")


def admin_connection(database_name="postgres"):
    return psycopg.connect(
        host=os.environ.get("PGHOST", "db"),
        port=int(os.environ.get("PGPORT", "5432")),
        user=os.environ.get("PGUSER", "cinema_admin"),
        password=os.environ.get("PGPASSWORD", ""),
        dbname=database_name,
    )


@pytest.fixture(scope="session", autouse=True)
def test_database():
    setup("cinema_test", "empty", reset=True)

    password_hash = hash_password(TEST_PASSWORD)
    with admin_connection("cinema_test") as connection:
        data_path = Path(__file__).parent / "control_data.sql"
        connection.execute(data_path.read_text(encoding="utf-8"), prepare=False)
        connection.execute(
            "UPDATE users SET password_hash = %s",
            (password_hash,),
        )
        connection.execute(
            "UPDATE users SET is_admin = TRUE WHERE user_name = 'boris'"
        )
        connection.commit()

    yield


@pytest.fixture
def db(test_database):
    connection = admin_connection("cinema_test")
    try:
        yield connection
    finally:
        connection.rollback()
        connection.close()

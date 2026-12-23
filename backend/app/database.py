"""Одно подключение к PostgreSQL на роль приложения."""

import os
from collections.abc import Iterator

from sqlalchemy import URL, create_engine
from sqlalchemy.orm import Session, sessionmaker


def create_database_url():
    return URL.create(
        "postgresql+psycopg",
        username=os.environ.get("APP_DB_USER", "cinema_app"),
        password=os.environ["APP_DB_PASSWORD"],
        host=os.environ.get("PGHOST", "db"),
        port=int(os.environ.get("PGPORT", "5432")),
        database=os.environ.get("APP_DB_NAME", "cinema_db"),
    )


engine = create_engine(
    create_database_url(),
    pool_pre_ping=True,
    pool_size=5,
    max_overflow=10,
)
SessionLocal = sessionmaker(bind=engine, expire_on_commit=False)


def get_session() -> Iterator[Session]:
    with SessionLocal() as session:
        yield session

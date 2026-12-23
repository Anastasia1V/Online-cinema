"""Общие функции для безопасного CRUD, фильтрации и пагинации."""

from fastapi import HTTPException, Query
from sqlalchemy import String, cast, select


class ListParams:
    def __init__(
        self,
        limit: int = Query(20, ge=1, le=100),
        offset: int = Query(0, ge=0),
        sort_by: str | None = None,
        order: str = Query("asc", pattern="^(asc|desc)$"),
        filter_by: str | None = None,
        filter_value: str | None = None,
    ):
        self.limit = limit
        self.offset = offset
        self.sort_by = sort_by
        self.order = order
        self.filter_by = filter_by
        self.filter_value = filter_value


def to_dict(row):
    result = {}
    for column in row.__table__.columns:
        if column.name != "password_hash":
            result[column.name] = getattr(row, column.name)
    return result


def get_column(model, name):
    if name == "password_hash" or name not in model.__table__.columns:
        raise HTTPException(400, f"Недопустимое поле: {name}")
    return getattr(model, name)


def get_list(session, model, params, statement=None):
    if statement is None:
        statement = select(model)

    if params.filter_by is not None and params.filter_value is not None:
        column = get_column(model, params.filter_by)
        statement = statement.where(cast(column, String) == params.filter_value)

    if params.sort_by is not None:
        column = get_column(model, params.sort_by)
        if params.order == "desc":
            statement = statement.order_by(column.desc())
        else:
            statement = statement.order_by(column.asc())

    # Первичный ключ в конце задаёт устойчивый порядок для LIMIT/OFFSET.
    primary_keys = list(model.__table__.primary_key.columns)
    statement = statement.order_by(*primary_keys)
    statement = statement.limit(params.limit).offset(params.offset)
    return [to_dict(row) for row in session.scalars(statement).all()]


def find(session, model, key):
    row = session.get(model, key)
    if row is None:
        raise HTTPException(404, "Запись не найдена")
    return row


def create(session, row):
    try:
        session.add(row)
        session.commit()
        session.refresh(row)
    except Exception:
        session.rollback()
        raise
    return to_dict(row)


def update(session, row, values):
    for name, value in values.items():
        setattr(row, name, value)
    try:
        session.commit()
        session.refresh(row)
    except Exception:
        session.rollback()
        raise
    return to_dict(row)


def delete(session, row):
    try:
        session.delete(row)
        session.commit()
    except Exception:
        session.rollback()
        raise

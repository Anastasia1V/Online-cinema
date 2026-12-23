"""Переводит типовые ошибки PostgreSQL в понятные HTTP-ответы."""

import logging

from fastapi.responses import JSONResponse
from sqlalchemy.exc import DBAPIError

ERRORS = {
    "23001": (409, "Нарушена связь с другой таблицей"),
    "22003": (400, "Числовое значение выходит за допустимые пределы"),
    "23505": (409, "Такая запись уже существует"),
    "23503": (409, "Нарушена связь с другой таблицей"),
    "23502": (400, "Не заполнено обязательное поле"),
    "23514": (400, "Значение нарушает правило базы данных"),
    "22001": (400, "Слишком длинное значение"),
    "40001": (409, "Конфликт транзакций, повторите запрос"),
    "40P01": (409, "Взаимная блокировка, повторите запрос"),
    "55P03": (409, "Запись занята, повторите запрос"),
    "42501": (403, "Недостаточно прав для операции"),
}


def database_error(request, error):
    original = getattr(error, "orig", None)
    code = getattr(original, "sqlstate", None)
    logging.warning(
        "Ошибка PostgreSQL %s при %s %s",
        code,
        request.method,
        request.url.path,
    )

    if code == "P0001":
        detail = getattr(
            getattr(original, "diag", None),
            "message_primary",
            "Операция отклонена базой данных",
        )
        status = 400
    elif code in ERRORS:
        status, detail = ERRORS[code]
    else:
        status, detail = 500, "Внутренняя ошибка базы данных"

    return JSONResponse(status_code=status, content={"detail": detail})


def add_error_handlers(app):
    app.add_exception_handler(DBAPIError, database_error)

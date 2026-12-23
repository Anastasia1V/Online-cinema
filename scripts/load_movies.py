"""Пакетная загрузка фильмов из CSV с проверкой и обработкой ошибок."""

import csv
import sys
from pathlib import Path

import psycopg

DEFAULT_FILE = Path(__file__).parent / "movies_batch.csv"


def validate(row):
    required_fields = {
        "movie_title",
        "release_year",
        "movie_duration",
        "age_restriction",
        "genres",
    }
    missing_fields = required_fields.difference(row.keys())
    if missing_fields:
        return "в CSV отсутствуют столбцы: " + ", ".join(sorted(missing_fields))

    if any(row[field] is None for field in required_fields):
        return "в строке не хватает значений столбцов"

    title = row["movie_title"].strip()
    if not title:
        return "пустое название"
    if len(title) > 150:
        return "название длиннее 150 символов"

    for field in ["release_year", "movie_duration", "age_restriction"]:
        if not row[field].lstrip("-").isdigit():
            return f"{field} должно быть числом"

    year = int(row["release_year"])
    duration = int(row["movie_duration"])
    age = int(row["age_restriction"])
    if not 1888 <= year <= 2100:
        return "год должен быть от 1888 до 2100"
    if duration <= 0:
        return "длительность должна быть положительной"
    if age not in {0, 6, 12, 16, 18}:
        return "недопустимый возрастной рейтинг"

    genres = [value.strip() for value in row["genres"].split(";")]
    if not 1 <= len(genres) <= 3 or any(not value for value in genres):
        return "укажите от одного до трёх жанров"
    if len(set(genres)) != len(genres):
        return "жанры не должны повторяться"
    return None


def insert_movie(connection, row):
    movie_id = connection.execute(
        """INSERT INTO movies
        (movie_title, release_year, movie_duration, age_restriction)
        VALUES (%s, %s, %s, %s) RETURNING movie_id""",
        (
            row["movie_title"],
            int(row["release_year"]),
            int(row["movie_duration"]),
            int(row["age_restriction"]),
        ),
    ).fetchone()[0]

    for raw_genre_name in row["genres"].split(";"):
        genre_name = raw_genre_name.strip()
        genre = connection.execute(
            "SELECT genre_id FROM genres WHERE genre_name = %s", (genre_name,)
        ).fetchone()
        if genre is None:
            raise ValueError(f"нет жанра {genre_name}")
        connection.execute(
            "INSERT INTO movie_genres (movie_id, genre_id) VALUES (%s, %s)",
            (movie_id, genre[0]),
        )


def load_row(connection, row):
    """Возвращает текст ошибки или None, если фильм загружен."""
    error = validate(row)
    if error is not None:
        return error
    try:
        # Вложенная транзакция = SAVEPOINT на одну строку
        with connection.transaction():
            insert_movie(connection, row)
    except (psycopg.Error, ValueError) as exception:
        return str(exception).split("\n")[0]
    return None


def load(path, database_name="cinema_db"):
    loaded = 0
    errors = []
    with psycopg.connect(dbname=database_name) as connection:
        with open(path, encoding="utf-8") as file:
            # Вся загрузка - одна транзакция
            with connection.transaction():
                for number, row in enumerate(csv.DictReader(file), start=2):
                    error = load_row(connection, row)
                    if error is None:
                        loaded += 1
                    else:
                        errors.append((number, error))
    return loaded, errors


if __name__ == "__main__":
    file_path = DEFAULT_FILE
    if len(sys.argv) > 1:
        file_path = sys.argv[1]
    loaded_count, error_list = load(file_path)
    print(f"Загружено фильмов: {loaded_count}")
    for line_number, message in error_list:
        print(f"Строка {line_number}: {message}")

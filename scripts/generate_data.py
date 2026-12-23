import argparse
import base64
import hashlib
import os
import random
import secrets
from datetime import date, datetime, time, timedelta, timezone
from decimal import Decimal
from typing import Iterable, Sequence

import psycopg
from faker import Faker
from psycopg.rows import dict_row

SMALL_DATA = {
    "users": 1_000,
    "movies": 500,
    "subscriptions": 200,
    "history": 2_000,
    "favorites": 2_000,
    "reviews": 500,
}

LARGE_DATA = {
    "users": 100_000,
    "movies": 5_000,
    "subscriptions": 20_000,
    "history": 200_000,
    "favorites": 50_000,
    "reviews": 30_000,
}

FEMALE_ADJECTIVES = [
    "Тихая",
    "Последняя",
    "Дальняя",
    "Забытая",
    "Ночная",
    "Северная",
    "Южная",
    "Скрытая",
    "Чужая",
    "Одинокая",
    "Невидимая",
    "Хрупкая",
    "Вечная",
    "Лунная",
    "Солнечная",
    "Золотая",
    "Серебряная",
    "Красная",
    "Белая",
    "Чёрная",
    "Синяя",
    "Бесконечная",
    "Тёмная",
    "Светлая",
    "Дикая",
    "Спящая",
    "Зимняя",
    "Летняя",
    "Осенняя",
    "Весенняя",
    "Тайная",
    "Опасная",
    "Странная",
    "Пылающая",
    "Долгая",
    "Ранняя",
    "Новая",
    "Старая",
    "Другая",
    "Потерянная",
    "Свободная",
    "Молчаливая",
    "Звёздная",
    "Роковая",
    "Дорогая",
    "Бесшумная",
    "Древняя",
    "Радужная",
]

FEMALE_NOUNS = [
    "дорога",
    "планета",
    "история",
    "станция",
    "долина",
    "память",
    "звезда",
    "легенда",
    "ночь",
    "комета",
    "гавань",
    "улица",
    "граница",
    "тайна",
    "надежда",
    "встреча",
    "экспедиция",
    "победа",
    "жизнь",
    "тишина",
    "свобода",
    "гора",
    "пустыня",
    "река",
    "страна",
    "мелодия",
    "тень",
    "весна",
    "осень",
    "зима",
    "истина",
    "ошибка",
    "улыбка",
    "письмо",
    "мечта",
    "комната",
    "картина",
    "площадь",
    "машина",
    "семья",
    "команда",
    "профессия",
    "галактика",
    "вселенная",
    "буря",
    "погоня",
    "игра",
    "власть",
    "судьба",
]


def make_password_hash(password: str) -> str:
    salt = secrets.token_bytes(16)
    iterations = 600_000
    digest = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt,
        iterations,
    )
    salt_text = base64.urlsafe_b64encode(salt).decode("ascii")
    digest_text = base64.urlsafe_b64encode(digest).decode("ascii")

    return f"pbkdf2_sha256${iterations}${salt_text}${digest_text}"


def copy_rows(
    conn: psycopg.Connection,
    table_name: str,
    columns: Sequence[str],
    rows: Iterable[Sequence[object]],
) -> None:
    column_sql = ", ".join(columns)
    query = f"COPY {table_name} ({column_sql}) FROM STDIN"

    with conn.cursor() as cur:
        with cur.copy(query) as copy:
            for row in rows:
                copy.write_row(row)


def read_dictionaries(
    database_url: str,
) -> tuple[list[int], dict[int, Decimal]]:
    with psycopg.connect(database_url, row_factory=dict_row) as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT genre_id FROM genres ORDER BY genre_id")
            genre_ids = [row["genre_id"] for row in cur.fetchall()]

            cur.execute(
                "SELECT type_id, monthly_price "
                "FROM subscription_types ORDER BY type_id"
            )
            type_prices = {
                row["type_id"]: row["monthly_price"]
                for row in cur.fetchall()
            }

    if len(genre_ids) != 20:
        raise RuntimeError("В таблице genres должно быть 20 записей.")

    if len(type_prices) != 3:
        raise RuntimeError(
            "В таблице subscription_types должно быть 3 записи."
        )

    return genre_ids, type_prices


def make_counts(
    user_count: int,
    total_count: int,
    max_per_user: int = 5,
) -> list[int]:
    if total_count > user_count * max_per_user:
        raise ValueError("Слишком много записей для заданного ограничения.")

    counts = [0] * user_count
    selected_slots = random.sample(
        range(user_count * max_per_user),
        total_count,
    )

    for slot in selected_slots:
        user_index = slot // max_per_user
        counts[user_index] += 1

    return counts


def make_movie_title(fake_ru: Faker, movie_number: int) -> str:
    title_number = movie_number - 1
    adjective_index = title_number // len(FEMALE_NOUNS)
    noun_index = title_number % len(FEMALE_NOUNS)

    if adjective_index < len(FEMALE_ADJECTIVES):
        adjective = FEMALE_ADJECTIVES[adjective_index]
        noun = FEMALE_NOUNS[noun_index]
        return f"{adjective} {noun}"

    title = fake_ru.sentence(nb_words=4).strip().rstrip(".")
    return f"{title} {movie_number}"


def make_unusable_credential() -> str:
    """Создаёт уникальный маркер для аккаунта без пароля для входа."""
    return f"disabled${secrets.token_urlsafe(32)}"


def make_users(
    count: int,
    fake_en: Faker,
) -> list[tuple[object, ...]]:
    users = []
    for number in range(1, count + 1):
        if number == 1:
            user_name = "admin"
            user_email = "admin@example.test"
        else:
            user_name = f"{fake_en.user_name()}_{number:06d}"
            user_email = f"{fake_en.user_name()}.{number:06d}@example.test"
        birthdate = fake_en.date_of_birth(
            minimum_age=18,
            maximum_age=80,
        )
        is_admin = number == 1
        users.append(
            (
                user_name[:50],
                user_email[:255],
                make_unusable_credential(),
                birthdate,
                is_admin,
            )
        )

    return users


def make_profiles(
    count: int,
    fake_ru: Faker,
) -> list[tuple[object, ...]]:
    profiles = []
    for user_id in range(1, count + 1):
        display_name = fake_ru.name()
        user_description = fake_ru.sentence(nb_words=10)
        profiles.append(
            (user_id, display_name[:80], user_description)
        )

    return profiles


def make_movies(
    count: int,
    fake_ru: Faker,
) -> list[tuple[object, ...]]:
    movies = []
    used_titles: set[str] = set()

    for movie_id in range(1, count + 1):
        title = make_movie_title(fake_ru, movie_id)
        while title in used_titles:
            title = f"{title} {movie_id}"
        used_titles.add(title)

        release_year = random.randint(1950, 2026)
        movie_duration = random.randint(78, 210)
        age_restriction = random.choice([0, 6, 12, 16, 18])
        movie_description = fake_ru.paragraph(nb_sentences=3)

        movies.append(
            (
                title[:150],
                release_year,
                movie_duration,
                age_restriction,
                movie_description,
            )
        )

    return movies


def make_movie_genres(
    movie_count: int,
    genre_ids: Sequence[int],
) -> list[tuple[int, int]]:
    links = []
    for movie_id in range(1, movie_count + 1):
        genre_count = random.randint(1, 3)
        selected_genres = random.sample(genre_ids, genre_count)
        for genre_id in selected_genres:
            links.append((movie_id, genre_id))

    return links


def make_subscriptions(
    user_count: int,
    count: int,
    today: date,
    type_prices: dict[int, Decimal],
) -> tuple[list[tuple[object, ...]], list[tuple[object, ...]]]:
    user_ids = random.sample(range(1, user_count + 1), count)
    type_ids = list(type_prices.keys())
    states = ["active", "expired", "future", "cancelled"]
    weights = [35, 40, 15, 10]

    subscriptions = []
    purchases = []

    for subscription_id, user_id in enumerate(user_ids, start=1):
        type_id = random.choice(type_ids)
        sub_state = random.choices(states, weights=weights, k=1)[0]

        if sub_state == "active":
            sub_start = today - timedelta(days=random.randint(1, 20))
            sub_end = today + timedelta(days=random.randint(1, 29))
        elif sub_state == "expired":
            sub_end = today - timedelta(days=random.randint(1, 120))
            sub_start = sub_end - timedelta(days=30)
        elif sub_state == "future":
            sub_start = today + timedelta(days=random.randint(1, 30))
            sub_end = sub_start + timedelta(days=30)
        else:
            sub_start = today - timedelta(days=random.randint(1, 60))
            sub_end = sub_start + timedelta(days=30)

        cancel_reason = None
        if sub_state == "cancelled":
            cancel_reason = "Отменено пользователем"

        subscriptions.append(
            (
                user_id,
                type_id,
                sub_start,
                sub_end,
                sub_state,
                cancel_reason,
            )
        )

        purchased_at = datetime.combine(
            sub_start,
            time(hour=10),
            tzinfo=timezone.utc,
        )
        purchases.append(
            (
                subscription_id,
                type_prices[type_id],
                purchased_at,
            )
        )

    return subscriptions, purchases


def make_history(
    user_count: int,
    movie_count: int,
    count: int,
    now: datetime,
) -> list[tuple[object, ...]]:
    counts = make_counts(user_count, count)
    history_rows = []

    for user_id, watch_count in enumerate(counts, start=1):
        movie_ids = random.sample(range(1, movie_count + 1), watch_count)
        for movie_id in movie_ids:
            days_ago = random.randint(0, 540)
            minutes_ago = random.randint(0, 1_440)
            watched_at = now - timedelta(
                days=days_ago,
                minutes=minutes_ago,
            )
            history_rows.append((user_id, movie_id, watched_at))

    return history_rows


def make_favorites(
    user_count: int,
    movie_count: int,
    count: int,
    now: datetime,
) -> list[tuple[object, ...]]:
    counts = make_counts(user_count, count)
    favorites = []

    for user_id, favorite_count in enumerate(counts, start=1):
        movie_ids = random.sample(range(1, movie_count + 1), favorite_count)
        for movie_id in movie_ids:
            days_ago = random.randint(0, 540)
            added_at = now - timedelta(days=days_ago)
            favorites.append((user_id, movie_id, added_at))

    return favorites


def make_reviews(
    user_count: int,
    movie_count: int,
    count: int,
    fake_ru: Faker,
    now: datetime,
) -> list[tuple[object, ...]]:
    user_review_counts = make_counts(user_count, count)
    reviews = []

    for user_id, review_count in enumerate(
        user_review_counts,
        start=1,
    ):
        movie_ids = random.sample(
            range(1, movie_count + 1),
            review_count,
        )

        for movie_id in movie_ids:
            days_ago = random.randint(0, 540)
            reviewed_at = now - timedelta(days=days_ago)
            review_rating = random.randint(1, 10)
            review_title = fake_ru.sentence(nb_words=5).rstrip(".")[:120]
            review_text = fake_ru.paragraph(nb_sentences=4)
            reviews.append(
                (
                    user_id,
                    movie_id,
                    review_rating,
                    review_title,
                    review_text,
                    reviewed_at,
                )
            )

    return reviews


def validate_data(
    conn: psycopg.Connection,
    expected: dict[str, int],
) -> None:
    with conn.cursor() as cur:
        for table_name, expected_count in expected.items():
            cur.execute(
                f"SELECT COUNT(*) AS row_count FROM {table_name}"
            )
            actual_count = cur.fetchone()["row_count"]
            if actual_count != expected_count:
                raise RuntimeError(
                    f"{table_name}: ожидалось {expected_count}, "
                    f"получено {actual_count}."
                )

        cur.execute(
            """
            SELECT EXISTS (
                SELECT 1
                FROM movies m
                LEFT JOIN movie_genres mg
                    ON mg.movie_id = m.movie_id
                GROUP BY m.movie_id
                HAVING COUNT(mg.genre_id) NOT BETWEEN 1 AND 3
            ) AS has_bad_genres
            """
        )
        if cur.fetchone()["has_bad_genres"]:
            raise RuntimeError(
                "У фильма должно быть от одного до трёх жанров."
            )

        for table_name in ("history", "favorites"):
            cur.execute(
                f"""
                SELECT EXISTS (
                    SELECT 1
                    FROM {table_name}
                    GROUP BY user_id
                    HAVING COUNT(*) > 5
                ) AS has_too_many
                """
            )
            if cur.fetchone()["has_too_many"]:
                raise RuntimeError(
                    "У пользователя больше пяти записей "
                    f"в {table_name}."
                )

        cur.execute(
            """
            SELECT
                (SELECT COUNT(*) FROM users) =
                (SELECT COUNT(*) FROM profiles) AS profiles_match
            """
        )
        if not cur.fetchone()["profiles_match"]:
            raise RuntimeError(
                "Количество профилей должно совпадать с количеством users."
            )

        cur.execute(
            """
            SELECT
                (SELECT COUNT(*) FROM subscriptions) =
                (SELECT COUNT(*) FROM purchases) AS purchases_match
            """
        )
        if not cur.fetchone()["purchases_match"]:
            raise RuntimeError(
                "Для каждой подписки должна быть одна покупка."
            )


def show_counts(conn: psycopg.Connection) -> None:
    table_names = [
        "users",
        "profiles",
        "movies",
        "genres",
        "subscription_types",
        "movie_genres",
        "subscriptions",
        "purchases",
        "history",
        "favorites",
        "reviews",
    ]

    with conn.cursor() as cur:
        for table_name in table_names:
            cur.execute(
                f"SELECT COUNT(*) AS row_count FROM {table_name}"
            )
            row_count = cur.fetchone()["row_count"]
            print(f"{table_name:22} {row_count:>10}")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Загрузка тестовых данных Online-cinema."
    )
    parser.add_argument(
        "--size",
        choices=["small", "large"],
        default="small",
        help=(
            "small: обычный набор, "
            "large: набор для проверки скорости."
        ),
    )
    parser.add_argument("--seed", type=int, default=2026)
    args = parser.parse_args()

    database_url = os.getenv("DATABASE_ADMIN_URL")
    if not database_url:
        database_url = psycopg.conninfo.make_conninfo(
            host=os.getenv("PGHOST", "db"),
            port=int(os.getenv("PGPORT", "5432")),
            user=os.getenv("PGUSER", "postgres"),
            password=os.getenv("PGPASSWORD", "postgres"),
            dbname=os.getenv("APP_DB_NAME", "cinema_db"),
        )

    random.seed(args.seed)
    Faker.seed(args.seed)
    fake_en = Faker("en_US")
    fake_ru = Faker("ru_RU")

    if args.size == "small":
        data_size = SMALL_DATA
    else:
        data_size = LARGE_DATA
    user_count = data_size["users"]
    movie_count = data_size["movies"]
    genre_ids, type_prices = read_dictionaries(database_url)
    now = datetime.now(timezone.utc)
    today = now.date()
    admin_password = os.getenv("SEED_ADMIN_PASSWORD")
    if not admin_password:
        raise RuntimeError("Не задан SEED_ADMIN_PASSWORD.")

    users = make_users(user_count, fake_en)
    profiles = make_profiles(user_count, fake_ru)
    movies = make_movies(movie_count, fake_ru)
    movie_genres = make_movie_genres(movie_count, genre_ids)
    subscriptions, purchases = make_subscriptions(
        user_count,
        data_size["subscriptions"],
        today,
        type_prices,
    )
    history = make_history(
        user_count,
        movie_count,
        data_size["history"],
        now,
    )
    favorites = make_favorites(
        user_count,
        movie_count,
        data_size["favorites"],
        now,
    )
    admin_password_hash = make_password_hash(admin_password)
    users[0] = (
        users[0][0],
        users[0][1],
        admin_password_hash,
        users[0][3],
        users[0][4],
    )
    reviews = make_reviews(
        user_count,
        movie_count,
        data_size["reviews"],
        fake_ru,
        now,
    )

    print(f"Загрузка набора: {args.size}")
    print(
        "Подготовка записей завершена. "
        "Подключение к PostgreSQL..."
    )

    with psycopg.connect(database_url, row_factory=dict_row) as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                TRUNCATE TABLE
                    purchases,
                    reviews,
                    favorites,
                    history,
                    profiles,
                    movie_genres,
                    subscriptions,
                    movies,
                    users
                RESTART IDENTITY CASCADE
                """
            )

        copy_rows(
            conn,
            "users",
            [
                "user_name",
                "user_email",
                "password_hash",
                "user_birthdate",
                "is_admin",
            ],
            users,
        )
        copy_rows(
            conn,
            "profiles",
            ["user_id", "display_name", "user_description"],
            profiles,
        )
        copy_rows(
            conn,
            "movies",
            [
                "movie_title",
                "release_year",
                "movie_duration",
                "age_restriction",
                "movie_description",
            ],
            movies,
        )
        copy_rows(
            conn,
            "movie_genres",
            ["movie_id", "genre_id"],
            movie_genres,
        )
        copy_rows(
            conn,
            "subscriptions",
            [
                "user_id",
                "type_id",
                "sub_start",
                "sub_end",
                "sub_state",
                "cancel_reason",
            ],
            subscriptions,
        )
        copy_rows(
            conn,
            "purchases",
            ["subscription_id", "payment_amount", "purchased_at"],
            purchases,
        )
        copy_rows(
            conn,
            "history",
            ["user_id", "movie_id", "watched_at"],
            history,
        )
        copy_rows(
            conn,
            "favorites",
            ["user_id", "movie_id", "added_at"],
            favorites,
        )
        copy_rows(
            conn,
            "reviews",
            [
                "user_id",
                "movie_id",
                "review_rating",
                "review_title",
                "review_text",
                "reviewed_at",
            ],
            reviews,
        )

        expected_counts = {
            "users": user_count,
            "profiles": user_count,
            "movies": movie_count,
            "genres": 20,
            "subscription_types": 3,
            "movie_genres": len(movie_genres),
            "subscriptions": data_size["subscriptions"],
            "purchases": data_size["subscriptions"],
            "history": data_size["history"],
            "favorites": data_size["favorites"],
            "reviews": data_size["reviews"],
        }
        validate_data(conn, expected_counts)

        if args.size == "large":
            total_records = sum(expected_counts.values())
            if total_records < 100_000:
                raise RuntimeError(
                    "Большой набор должен содержать не менее 100 000 строк."
                )

        with conn.cursor() as cur:
            cur.execute("ANALYZE")
            cur.execute("SELECT refresh_monthly_revenue()")

        show_counts(conn)

    print("Тестовые данные успешно загружены.")
    print("Администратор: admin@example.test")
    print("Пароль администратора задан через SEED_ADMIN_PASSWORD.")
    print("Пароли остальных сгенерированных пользователей неизвестны.")


if __name__ == "__main__":
    main()

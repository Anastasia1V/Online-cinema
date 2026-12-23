from concurrent.futures import ThreadPoolExecutor
import os

import psycopg


def connect():
    return psycopg.connect(
        host=os.environ.get("PGHOST", "db"),
        port=int(os.environ.get("PGPORT", "5432")),
        user=os.environ.get("PGUSER", "cinema_admin"),
        password=os.environ.get("PGPASSWORD", ""),
        dbname="cinema_test",
    )


def buy_subscription(_):
    with connect() as connection:
        row = connection.execute(
            "SELECT buy_subscription(3, 1, 1)"
        ).fetchone()
        return row[0]


def test_parallel_purchases_are_serialized():
    with ThreadPoolExecutor(max_workers=2) as executor:
        subscription_ids = list(executor.map(buy_subscription, [1, 2]))

    assert len(set(subscription_ids)) == 2

    with connect() as connection:
        rows = connection.execute(
            """SELECT sub_state, COUNT(*)
            FROM subscriptions
            WHERE subscription_id = ANY(%s)
            GROUP BY sub_state""",
            (subscription_ids,),
        ).fetchall()
        states = {state: count for state, count in rows}
        assert states.get("active") == 1
        assert states.get("future") == 1

        connection.execute(
            "DELETE FROM purchases WHERE subscription_id = ANY(%s)",
            (subscription_ids,),
        )
        connection.execute(
            "DELETE FROM subscriptions WHERE subscription_id = ANY(%s)",
            (subscription_ids,),
        )


def test_partial_unique_index_rejects_second_active_subscription():
    with connect() as connection:
        try:
            with connection.transaction():
                # Отключаем триггеры только в этом учебном тесте, чтобы
                # проверить именно частичный уникальный индекс.
                connection.execute(
                    "SET LOCAL session_replication_role = 'replica'"
                )
                connection.execute(
                    """INSERT INTO subscriptions
                    (user_id, type_id, sub_start, sub_end, sub_state)
                    VALUES (3, 1, CURRENT_DATE, CURRENT_DATE + 5, 'active')"""
                )
                connection.execute(
                    """INSERT INTO subscriptions
                    (user_id, type_id, sub_start, sub_end, sub_state)
                    VALUES (3, 1, CURRENT_DATE + 20,
                            CURRENT_DATE + 27, 'active')"""
                )
        except psycopg.errors.UniqueViolation as error:
            assert error.sqlstate == '23505'
        else:
            raise AssertionError("Вторая активная подписка была разрешена")

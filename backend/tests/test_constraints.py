import psycopg
import pytest


BAD_COMMANDS = [
    "INSERT INTO genres (genre_name) VALUES ('Драма')",
    """INSERT INTO reviews (user_id, movie_id, review_rating, review_title)
    VALUES (1, 1, 11, 'Слишком высокая оценка')""",
    """INSERT INTO movies
    (movie_title, release_year, movie_duration, age_restriction)
    VALUES ('Некорректный фильм', 2020, 0, 0)""",
    """INSERT INTO subscriptions
    (user_id, type_id, sub_start, sub_end, sub_state)
    VALUES (3, 1, '2026-01-15', '2026-01-15', 'expired')""",
    """INSERT INTO history (user_id, movie_id, watched_at)
    VALUES (1, 1, NOW() + INTERVAL '1 day')""",
    "DELETE FROM subscriptions WHERE subscription_id = 1",
]


@pytest.mark.parametrize("command", BAD_COMMANDS)
def test_bad_command_is_rejected(db, command):
    with pytest.raises(psycopg.Error):
        db.execute(command)


def test_age_rating_does_not_block_history(db):
    db.execute(
        """INSERT INTO history (user_id, movie_id, watched_at)
        VALUES (3, 3, NOW())"""
    )
    row = db.execute(
        """SELECT COUNT(*) FROM history
        WHERE user_id = 3 AND movie_id = 3"""
    ).fetchone()
    assert row[0] == 1


def test_active_subscription_partial_unique_index(db):
    db.execute(
        """INSERT INTO subscriptions
        (user_id, type_id, sub_start, sub_end, sub_state)
        VALUES (3, 1, CURRENT_DATE, CURRENT_DATE + 10, 'active')"""
    )
    with pytest.raises(psycopg.Error):
        db.execute(
            """INSERT INTO subscriptions
            (user_id, type_id, sub_start, sub_end, sub_state)
            VALUES (3, 1, CURRENT_DATE, CURRENT_DATE + 20, 'active')"""
        )


def test_review_and_purchase_unique_constraints(db):
    with pytest.raises(psycopg.errors.UniqueViolation):
        with db.transaction():
            db.execute(
                """INSERT INTO reviews
                (user_id, movie_id, review_rating, review_title)
                VALUES (3, 1, 9, 'Первый отзыв')"""
            )
            db.execute(
                """INSERT INTO reviews
                (user_id, movie_id, review_rating, review_title)
                VALUES (3, 1, 8, 'Повторный отзыв')"""
            )

    with pytest.raises(psycopg.errors.UniqueViolation):
        with db.transaction():
            db.execute(
                """INSERT INTO purchases (subscription_id, payment_amount)
                VALUES (1, 100)"""
            )


def test_audit_has_no_password_hash(db):
    db.execute("UPDATE users SET user_name = 'anna_updated' WHERE user_id = 1")
    row = db.execute(
        """SELECT operation_type, old_data, new_data
        FROM audit_log ORDER BY audit_id DESC LIMIT 1"""
    ).fetchone()
    assert row[0] == "UPDATE"
    assert row[1]["user_name"] == "anna"
    assert "password_hash" not in row[2]


def test_cancel_reason_must_match_subscription_state(db):
    with pytest.raises(psycopg.errors.CheckViolation):
        db.execute(
            """INSERT INTO subscriptions
            (user_id, type_id, sub_start, sub_end, sub_state, cancel_reason)
            VALUES (3, 1, CURRENT_DATE, CURRENT_DATE + 5,
                    'cancelled', '   ')"""
        )

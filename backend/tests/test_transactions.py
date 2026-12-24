import psycopg
import pytest


def count(db, table):
    return db.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]


def test_buy_subscription_changes_two_tables(db):
    before = (count(db, "subscriptions"), count(db, "purchases"))
    db.execute("SELECT buy_subscription(3, 1, 2)")
    after = (count(db, "subscriptions"), count(db, "purchases"))
    assert after == (before[0] + 1, before[1] + 1)


def test_registration_rolls_back_user_and_profile(db):
    before_users = count(db, "users")
    before_profiles = count(db, "profiles")
    with pytest.raises(psycopg.Error):
        with db.transaction():
            user_id = db.execute(
                """INSERT INTO users
                (user_name, user_email, password_hash, user_birthdate)
                VALUES ('rollback_user', 'rollback@example.test', 'hash',
                        '1995-01-01')
                RETURNING user_id"""
            ).fetchone()[0]
            db.execute(
                "INSERT INTO profiles (user_id, display_name) "
                "VALUES (%s, NULL)",
                (user_id,),
            )
    assert count(db, "users") == before_users
    assert count(db, "profiles") == before_profiles


def test_subscription_and_purchase_roll_back_together(db):
    before_subscriptions = count(db, "subscriptions")
    before_purchases = count(db, "purchases")
    with pytest.raises(psycopg.Error):
        with db.transaction():
            db.execute(
                """CREATE OR REPLACE FUNCTION test_reject_purchase()
                RETURNS TRIGGER LANGUAGE plpgsql AS $$
                BEGIN
                    RAISE EXCEPTION 'Искусственная ошибка для теста';
                END;
                $$"""
            )
            db.execute(
                """CREATE TRIGGER test_reject_purchase_trigger
                BEFORE INSERT ON purchases
                FOR EACH ROW EXECUTE FUNCTION test_reject_purchase()"""
            )
            db.execute("SELECT buy_subscription(3, 1, 1)")
    assert count(db, "subscriptions") == before_subscriptions
    assert count(db, "purchases") == before_purchases


def test_cancel_subscription_twice_is_rejected(db):
    subscription_id = db.execute(
        "SELECT buy_subscription(3, 1, 1)"
    ).fetchone()[0]
    db.execute("SELECT cancel_subscription(3, %s, 'Тест отмены')",
               (subscription_id,))
    with pytest.raises(psycopg.Error):
        db.execute(
            "SELECT cancel_subscription(3, %s, 'Повторная отмена')",
            (subscription_id,),
        )

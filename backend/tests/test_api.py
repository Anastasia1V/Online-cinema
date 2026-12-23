import os

import psycopg
from fastapi.testclient import TestClient

from app.main import app
from conftest import TEST_PASSWORD

client = TestClient(app)


def get_token(user_name):
    response = client.post(
        "/auth/login",
        json={"user_name": user_name, "password": TEST_PASSWORD},
    )
    assert response.status_code == 200
    return response.json()["access_token"]


def auth_headers(user_name):
    token = get_token(user_name)
    return {"Authorization": f"Bearer {token}"}


def test_web_client_exposes_public_registration_form():
    response = client.get("/")
    assert response.status_code == 200
    assert 'id="register-form"' in response.text
    assert 'name="user_email"' in response.text
    assert 'name="password"' in response.text


def test_self_registration_is_available_without_admin():
    response = client.post(
        "/auth/register",
        json={
            "user_name": "new_user_2026",
            "user_email": "new_user_2026@example.test",
            "password": "New-password-2026",
            "user_birthdate": "1995-05-10",
            "display_name": "Новый пользователь",
        },
    )
    assert response.status_code == 201
    assert response.json()["user_name"] == "new_user_2026"

    login = client.post(
        "/auth/login",
        json={
            "user_name": "new_user_2026",
            "password": "New-password-2026",
        },
    )
    assert login.status_code == 200
    token = login.json()["access_token"]
    profile = client.get(
        "/my/profile",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert profile.status_code == 200
    assert profile.json()["display_name"] == "Новый пользователь"


def test_public_read_with_pagination_and_sort():
    response = client.get(
        "/movies?limit=2&sort_by=movie_title&order=desc"
    )
    assert response.status_code == 200
    assert [movie["movie_title"] for movie in response.json()] == ["C", "B"]


def test_user_cannot_use_admin_routes():
    user_headers = auth_headers("anna")
    admin_headers = auth_headers("boris")
    assert client.get("/admin/users", headers=user_headers).status_code == 403
    assert client.get("/admin/users").status_code == 401
    assert client.get("/admin/users", headers=admin_headers).status_code == 200


def test_admin_crud():
    headers = auth_headers("boris")
    created = client.post(
        "/admin/genres",
        json={"genre_name": "Тестовый жанр"},
        headers=headers,
    )
    assert created.status_code == 201
    url = f"/admin/genres/{created.json()['genre_id']}"
    changed = client.patch(
        url,
        json={"genre_name": "Тестовый жанр 2"},
        headers=headers,
    )
    assert changed.status_code == 200
    assert changed.json()["genre_name"] == "Тестовый жанр 2"
    assert client.delete(url, headers=headers).status_code == 204
    assert client.get(url, headers=headers).status_code == 404


def test_validation_and_database_errors():
    headers = auth_headers("boris")
    bad = client.post(
        "/admin/genres",
        json={"genre_name": ""},
        headers=headers,
    )
    assert bad.status_code == 422

    duplicate = client.post(
        "/admin/genres",
        json={"genre_name": "Драма"},
        headers=headers,
    )
    assert duplicate.status_code == 409


def test_review_does_not_require_watch_history():
    headers = auth_headers("anna")
    history_before = client.get("/my/history", headers=headers).json()
    assert all(row["movie_id"] != 3 for row in history_before)

    review = {"review_rating": 8, "review_title": "Хорошо"}
    first = client.post(
        "/my/reviews/3",
        json=review,
        headers=headers,
    )
    assert first.status_code == 201

    second = client.post(
        "/my/reviews/3",
        json=review,
        headers=headers,
    )
    assert second.status_code == 409

    history_after = client.get("/my/history", headers=headers).json()
    assert all(row["movie_id"] != 3 for row in history_after)


def test_user_business_scenarios():
    headers = auth_headers("anna")
    assert client.post(
        "/my/favorites/2",
        headers=headers,
    ).status_code == 201
    assert client.delete(
        "/my/favorites/2",
        headers=headers,
    ).status_code == 204

    bought = client.post(
        "/my/subscriptions",
        json={"type_id": 1, "months": 1},
        headers=headers,
    )
    assert bought.status_code == 201
    assert bought.json()["purchase"] is not None

    subscription_id = bought.json()["subscription_id"]
    cancelled = client.post(
        f"/my/subscriptions/{subscription_id}/cancel",
        json={"reason": "Передумал"},
        headers=headers,
    )
    assert cancelled.status_code == 200
    assert cancelled.json()["sub_state"] == "cancelled"

    with psycopg.connect(
        host=os.environ.get("PGHOST", "db"),
        port=int(os.environ.get("PGPORT", "5432")),
        user=os.environ.get("PGUSER", "cinema_admin"),
        password=os.environ.get("PGPASSWORD", ""),
        dbname="cinema_test",
    ) as connection:
        connection.execute(
            "DELETE FROM purchases WHERE subscription_id = %s",
            (subscription_id,),
        )
        connection.execute(
            "DELETE FROM subscriptions WHERE subscription_id = %s",
            (subscription_id,),
        )


def test_report_api():
    headers = auth_headers("boris")
    response = client.get(
        "/reports/08_monthly_revenue_report",
        headers=headers,
    )
    assert response.status_code == 200
    assert len(response.json()) == 3

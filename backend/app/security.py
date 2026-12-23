"""Хеширование паролей и создание JWT-токенов."""

import base64
import hashlib
import hmac
import os
import secrets
from datetime import datetime, timedelta, timezone

import jwt

PASSWORD_ITERATIONS = 600_000
PASSWORD_SALT_SIZE = 16
TOKEN_LIFETIME_HOURS = 12
TOKEN_ALGORITHM = "HS256"


def hash_password(password: str) -> str:
    salt = secrets.token_bytes(PASSWORD_SALT_SIZE)
    digest = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt,
        PASSWORD_ITERATIONS,
    )
    salt_text = base64.urlsafe_b64encode(salt).decode("ascii")
    digest_text = base64.urlsafe_b64encode(digest).decode("ascii")
    return (
        f"pbkdf2_sha256${PASSWORD_ITERATIONS}"
        f"${salt_text}${digest_text}"
    )


def verify_password(password: str, stored_hash: str) -> bool:
    try:
        algorithm, iterations_text, salt_text, hash_text = (
            stored_hash.split("$")
        )
        if algorithm != "pbkdf2_sha256":
            return False
        iterations = int(iterations_text)
        if not 10_000 <= iterations <= PASSWORD_ITERATIONS:
            return False
        salt = base64.urlsafe_b64decode(salt_text.encode("ascii"))
        expected = base64.urlsafe_b64decode(hash_text.encode("ascii"))
    except (ValueError, TypeError):
        return False

    actual = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt,
        iterations,
    )
    return hmac.compare_digest(actual, expected)


def get_jwt_secret() -> str:
    secret = os.getenv("JWT_SECRET")
    if not secret:
        raise RuntimeError("Не задан JWT_SECRET.")
    return secret


def create_access_token(user_id: int) -> str:
    issued_at = datetime.now(timezone.utc)
    expires_at = issued_at + timedelta(hours=TOKEN_LIFETIME_HOURS)
    payload = {
        "sub": str(user_id),
        "iat": issued_at,
        "exp": expires_at,
    }
    return jwt.encode(payload, get_jwt_secret(), algorithm=TOKEN_ALGORITHM)


def read_access_token(token: str) -> int | None:
    try:
        payload = jwt.decode(
            token,
            get_jwt_secret(),
            algorithms=[TOKEN_ALGORITHM],
        )
        user_id = int(payload["sub"])
    except (jwt.InvalidTokenError, KeyError, TypeError, ValueError, RuntimeError):
        return None
    if user_id <= 0:
        return None
    return user_id

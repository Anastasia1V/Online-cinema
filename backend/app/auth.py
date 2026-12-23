"""Проверка JWT и получение пользователя из базы данных."""

from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_session
from app.models import User
from app.security import read_access_token

bearer = HTTPBearer(auto_error=False)


def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer),
    session: Session = Depends(get_session),
):
    if credentials is None or credentials.scheme.lower() != "bearer":
        raise HTTPException(401, "Требуется авторизация")

    user_id = read_access_token(credentials.credentials)
    if user_id is None:
        raise HTTPException(401, "Срок действия токена истёк или токен неверен")

    user = session.scalar(select(User).where(User.user_id == user_id))
    if user is None:
        raise HTTPException(401, "Пользователь не найден")
    return user


def get_admin(user: User = Depends(get_current_user)):
    if not user.is_admin:
        raise HTTPException(403, "Доступно только администратору")
    return user

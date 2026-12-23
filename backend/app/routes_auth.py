"""Публичная регистрация, вход и получение своего аккаунта."""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app import common, models, schemas
from app.auth import get_current_user
from app.database import get_session
from app.security import create_access_token, hash_password, verify_password

router = APIRouter(prefix="/auth", tags=["authentication"])


@router.post("/register", status_code=201)
def register(
    data: schemas.RegisterData,
    session: Session = Depends(get_session),
):
    """Создаёт учётную запись и профиль в одной транзакции."""
    user = models.User(
        user_name=data.user_name,
        user_email=data.user_email,
        password_hash=hash_password(data.password),
        user_birthdate=data.user_birthdate,
    )

    try:
        session.add(user)
        session.flush()
        profile = models.Profile(
            user_id=user.user_id,
            display_name=data.display_name,
        )
        session.add(profile)
        session.commit()
    except IntegrityError:
        session.rollback()
        raise HTTPException(
            409,
            "Пользователь с таким логином или email уже существует",
        )
    except Exception:
        session.rollback()
        raise

    return {
        "user_id": user.user_id,
        "user_name": user.user_name,
        "user_email": user.user_email,
        "display_name": profile.display_name,
    }


@router.post("/login")
def login(
    data: schemas.LoginData,
    session: Session = Depends(get_session),
):
    user = session.scalar(
        select(models.User).where(models.User.user_name == data.user_name)
    )

    if user is None or not verify_password(data.password, user.password_hash):
        raise HTTPException(401, "Неверный логин или пароль")

    return {
        "access_token": create_access_token(user.user_id),
        "token_type": "bearer",
    }


@router.get("/me")
def get_me(
    user: models.User = Depends(get_current_user),
    session: Session = Depends(get_session),
):
    profile = session.get(models.Profile, user.user_id)
    result = common.to_dict(user)
    result["profile"] = common.to_dict(profile) if profile else None
    return result

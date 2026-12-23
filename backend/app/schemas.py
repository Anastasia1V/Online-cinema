"""Pydantic-модели: проверяют формат данных до обращения к PostgreSQL."""

from datetime import date, datetime
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator

AgeRestriction = Literal[0, 6, 12, 16, 18]
SubscriptionState = Literal["active", "expired", "future", "cancelled"]
EMAIL_PATTERN = r"^[^@\s]+@[^@\s]+\.[^@\s]+$"


class InputModel(BaseModel):
    model_config = ConfigDict(extra="forbid")


class RegisterData(InputModel):
    user_name: str = Field(min_length=3, max_length=50)
    user_email: str = Field(max_length=255, pattern=EMAIL_PATTERN)
    password: str = Field(min_length=8, max_length=100)
    user_birthdate: date
    display_name: str = Field(min_length=1, max_length=100)

    @field_validator("user_name", "user_email", "display_name")
    @classmethod
    def strip_required_text(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("Поле не может быть пустым.")
        return value

    @field_validator("user_email")
    @classmethod
    def normalize_email(cls, value: str) -> str:
        return value.lower()

    @field_validator("user_birthdate")
    @classmethod
    def birthdate_is_not_in_future(cls, value: date) -> date:
        if value > date.today():
            raise ValueError("Дата рождения не может быть в будущем.")
        return value


class LoginData(InputModel):
    user_name: str = Field(min_length=1, max_length=50)
    password: str = Field(min_length=1, max_length=100)


class ProfileUpdate(InputModel):
    display_name: str | None = Field(None, min_length=1, max_length=100)
    user_description: str | None = None


class MovieCreate(InputModel):
    movie_title: str = Field(min_length=1, max_length=150)
    release_year: int = Field(ge=1888, le=2100)
    movie_duration: int = Field(gt=0)
    age_restriction: AgeRestriction
    movie_description: str | None = None


class MovieUpdate(InputModel):
    movie_title: str | None = Field(None, min_length=1, max_length=150)
    release_year: int | None = Field(None, ge=1888, le=2100)
    movie_duration: int | None = Field(None, gt=0)
    age_restriction: AgeRestriction | None = None
    movie_description: str | None = None


class GenreCreate(InputModel):
    genre_name: str = Field(min_length=1, max_length=60)
    genre_description: str | None = None


class GenreUpdate(InputModel):
    genre_name: str | None = Field(None, min_length=1, max_length=60)
    genre_description: str | None = None


class SubscriptionTypeCreate(InputModel):
    type_name: str = Field(min_length=1, max_length=60)
    monthly_price: Decimal = Field(ge=0, max_digits=10, decimal_places=2)
    type_description: str | None = None


class SubscriptionTypeUpdate(InputModel):
    type_name: str | None = Field(None, min_length=1, max_length=60)
    monthly_price: Decimal | None = Field(
        None, ge=0, max_digits=10, decimal_places=2
    )
    type_description: str | None = None


class MovieGenreData(InputModel):
    movie_id: int = Field(gt=0)
    genre_id: int = Field(gt=0)


class ReviewData(InputModel):
    review_rating: int = Field(ge=1, le=10)
    review_title: str = Field(min_length=1, max_length=120)
    review_text: str | None = None


class ReviewUpdate(InputModel):
    review_rating: int | None = Field(None, ge=1, le=10)
    review_title: str | None = Field(None, min_length=1, max_length=120)
    review_text: str | None = None


class WatchData(InputModel):
    movie_id: int = Field(gt=0)
    watched_at: datetime | None = None


class UserAdminUpdate(InputModel):
    user_name: str | None = Field(None, min_length=3, max_length=50)
    user_email: str | None = Field(None, max_length=255, pattern=EMAIL_PATTERN)
    password: str | None = Field(None, min_length=8, max_length=100)
    user_birthdate: date | None = None


class BuyData(InputModel):
    type_id: int = Field(gt=0)
    months: int = Field(ge=1, le=12)


class CancelData(InputModel):
    reason: str = Field(min_length=1, max_length=200)

    @field_validator("reason")
    @classmethod
    def strip_reason(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("Укажите причину отмены.")
        return value

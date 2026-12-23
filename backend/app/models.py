"""ORM-модели соответствуют database/schema.sql и миграциям Alembic."""

from datetime import date, datetime
from decimal import Decimal

from sqlalchemy import (
    BigInteger,
    CheckConstraint,
    ForeignKey,
    Identity,
    Index,
    Numeric,
    String,
    Text,
    UniqueConstraint,
    text,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from sqlalchemy.types import Date, DateTime, Integer


class Base(DeclarativeBase):
    pass


def id_column():
    return mapped_column(
        BigInteger,
        Identity(always=True),
        primary_key=True,
    )


class User(Base):
    __tablename__ = "users"
    __table_args__ = (
        CheckConstraint(
            "length(btrim(user_name)) > 0",
            name="chk_user_name_not_empty",
        ),
        CheckConstraint(
            "length(btrim(user_email)) > 0",
            name="chk_user_email_not_empty",
        ),
    )

    user_id: Mapped[int] = id_column()
    user_name: Mapped[str] = mapped_column(String(50), unique=True)
    user_email: Mapped[str] = mapped_column(String(255), unique=True)
    password_hash: Mapped[str] = mapped_column(String(255))
    user_birthdate: Mapped[date] = mapped_column(Date)
    is_admin: Mapped[bool] = mapped_column(server_default=text("false"))
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=text("now()")
    )


class Profile(Base):
    __tablename__ = "profiles"
    __table_args__ = (
        CheckConstraint(
            "length(btrim(display_name)) > 0",
            name="chk_display_name_not_empty",
        ),
    )

    user_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey(
            "users.user_id",
            ondelete="CASCADE",
            onupdate="RESTRICT",
        ),
        primary_key=True,
        autoincrement=False,
    )
    display_name: Mapped[str] = mapped_column(String(100))
    user_description: Mapped[str | None] = mapped_column(Text)


class Movie(Base):
    __tablename__ = "movies"
    __table_args__ = (
        CheckConstraint(
            "release_year BETWEEN 1888 AND 2100",
            name="movies_release_year_check",
        ),
        CheckConstraint(
            "movie_duration > 0",
            name="movies_movie_duration_check",
        ),
        CheckConstraint(
            "age_restriction IN (0, 6, 12, 16, 18)",
            name="movies_age_restriction_check",
        ),
        CheckConstraint(
            "length(btrim(movie_title)) > 0",
            name="chk_movie_title_not_empty",
        ),
    )

    movie_id: Mapped[int] = id_column()
    movie_title: Mapped[str] = mapped_column(String(150))
    release_year: Mapped[int] = mapped_column(Integer)
    movie_duration: Mapped[int] = mapped_column(Integer)
    age_restriction: Mapped[int] = mapped_column(Integer)
    movie_description: Mapped[str | None] = mapped_column(Text)


class Genre(Base):
    __tablename__ = "genres"
    __table_args__ = (
        CheckConstraint(
            "length(btrim(genre_name)) > 0",
            name="chk_genre_name_not_empty",
        ),
    )

    genre_id: Mapped[int] = id_column()
    genre_name: Mapped[str] = mapped_column(String(60), unique=True)
    genre_description: Mapped[str | None] = mapped_column(Text)


class MovieGenre(Base):
    __tablename__ = "movie_genres"

    movie_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey(
            "movies.movie_id",
            ondelete="CASCADE",
            onupdate="RESTRICT",
        ),
        primary_key=True,
    )
    genre_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey(
            "genres.genre_id",
            ondelete="RESTRICT",
            onupdate="RESTRICT",
        ),
        primary_key=True,
    )


class History(Base):
    __tablename__ = "history"

    history_id: Mapped[int] = id_column()
    user_id: Mapped[int] = mapped_column(
        ForeignKey(
            "users.user_id",
            ondelete="CASCADE",
            onupdate="RESTRICT",
        )
    )
    movie_id: Mapped[int] = mapped_column(
        ForeignKey(
            "movies.movie_id",
            ondelete="RESTRICT",
            onupdate="RESTRICT",
        )
    )
    watched_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=text("now()")
    )


class Favorite(Base):
    __tablename__ = "favorites"

    user_id: Mapped[int] = mapped_column(
        ForeignKey(
            "users.user_id",
            ondelete="CASCADE",
            onupdate="RESTRICT",
        ),
        primary_key=True,
    )
    movie_id: Mapped[int] = mapped_column(
        ForeignKey(
            "movies.movie_id",
            ondelete="CASCADE",
            onupdate="RESTRICT",
        ),
        primary_key=True,
    )
    added_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=text("now()")
    )


class Review(Base):
    __tablename__ = "reviews"
    __table_args__ = (
        UniqueConstraint(
            "user_id",
            "movie_id",
            name="uq_review_user_movie",
        ),
        CheckConstraint(
            "review_rating BETWEEN 1 AND 10",
            name="reviews_review_rating_check",
        ),
        CheckConstraint(
            "length(btrim(review_title)) > 0",
            name="chk_review_title_not_empty",
        ),
    )

    review_id: Mapped[int] = id_column()
    user_id: Mapped[int] = mapped_column(
        ForeignKey(
            "users.user_id",
            ondelete="CASCADE",
            onupdate="RESTRICT",
        )
    )
    movie_id: Mapped[int] = mapped_column(
        ForeignKey(
            "movies.movie_id",
            ondelete="RESTRICT",
            onupdate="RESTRICT",
        )
    )
    review_rating: Mapped[int] = mapped_column(Integer)
    review_title: Mapped[str] = mapped_column(String(120))
    review_text: Mapped[str | None] = mapped_column(Text)
    reviewed_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=text("now()")
    )


class SubscriptionType(Base):
    __tablename__ = "subscription_types"
    __table_args__ = (
        CheckConstraint(
            "monthly_price >= 0",
            name="subscription_types_monthly_price_check",
        ),
        CheckConstraint(
            "length(btrim(type_name)) > 0",
            name="chk_subscription_type_name_not_empty",
        ),
    )

    type_id: Mapped[int] = id_column()
    type_name: Mapped[str] = mapped_column(String(60), unique=True)
    monthly_price: Mapped[Decimal] = mapped_column(Numeric(10, 2))
    type_description: Mapped[str | None] = mapped_column(Text)


class Subscription(Base):
    __tablename__ = "subscriptions"
    __table_args__ = (
        CheckConstraint(
            "sub_end > sub_start",
            name="chk_subscription_period",
        ),
        CheckConstraint(
            "sub_state IN ('active', 'expired', 'future', 'cancelled')",
            name="subscriptions_sub_state_check",
        ),
        CheckConstraint(
            "((sub_state = 'cancelled' AND length(btrim(cancel_reason)) > 0) "
            "OR (sub_state <> 'cancelled' AND cancel_reason IS NULL))",
            name="chk_cancel_reason_state",
        ),
        Index(
            "uq_subscriptions_one_active_per_user",
            "user_id",
            unique=True,
            postgresql_where=text("sub_state = 'active'"),
        ),
    )

    subscription_id: Mapped[int] = id_column()
    user_id: Mapped[int] = mapped_column(
        ForeignKey(
            "users.user_id",
            ondelete="RESTRICT",
            onupdate="RESTRICT",
        )
    )
    type_id: Mapped[int] = mapped_column(
        ForeignKey(
            "subscription_types.type_id",
            ondelete="RESTRICT",
            onupdate="RESTRICT",
        )
    )
    sub_start: Mapped[date] = mapped_column(Date)
    sub_end: Mapped[date] = mapped_column(Date)
    sub_state: Mapped[str] = mapped_column(String(20))
    cancel_reason: Mapped[str | None] = mapped_column(String(200))


class Purchase(Base):
    __tablename__ = "purchases"
    __table_args__ = (
        UniqueConstraint(
            "subscription_id",
            name="uq_purchase_subscription",
        ),
        CheckConstraint(
            "payment_amount >= 0",
            name="purchases_payment_amount_check",
        ),
    )

    purchase_id: Mapped[int] = id_column()
    subscription_id: Mapped[int] = mapped_column(
        ForeignKey(
            "subscriptions.subscription_id",
            ondelete="RESTRICT",
            onupdate="RESTRICT",
        )
    )
    payment_amount: Mapped[Decimal] = mapped_column(Numeric(10, 2))
    purchased_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=text("now()")
    )


class AuditLog(Base):
    __tablename__ = "audit_log"

    audit_id: Mapped[int] = id_column()
    table_name: Mapped[str] = mapped_column(String(80))
    operation_type: Mapped[str] = mapped_column(String(10))
    changed_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=text("now()")
    )
    old_data: Mapped[dict | None] = mapped_column(JSONB)
    new_data: Mapped[dict | None] = mapped_column(JSONB)

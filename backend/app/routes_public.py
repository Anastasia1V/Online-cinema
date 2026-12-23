"""Публичное чтение каталога, справочников и отзывов."""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app import common, models
from app.database import get_session

router = APIRouter(tags=["public"])


@router.get("/movies")
def get_movies(
    title: str | None = Query(None, max_length=150),
    genre_id: int | None = Query(None, gt=0),
    params: common.ListParams = Depends(),
    session: Session = Depends(get_session),
):
    statement = select(models.Movie)
    if title:
        statement = statement.where(
            func.lower(models.Movie.movie_title).contains(
                title.strip().lower(), autoescape=True
            )
        )
    if genre_id is not None:
        statement = statement.join(
            models.MovieGenre,
            models.MovieGenre.movie_id == models.Movie.movie_id,
        ).where(models.MovieGenre.genre_id == genre_id)
    return common.get_list(session, models.Movie, params, statement)


@router.get("/movies/{movie_id}")
def get_movie(movie_id: int, session: Session = Depends(get_session)):
    movie = common.find(session, models.Movie, movie_id)
    result = common.to_dict(movie)
    genre_statement = (
        select(models.Genre.genre_id, models.Genre.genre_name)
        .join(
            models.MovieGenre,
            models.MovieGenre.genre_id == models.Genre.genre_id,
        )
        .where(models.MovieGenre.movie_id == movie_id)
        .order_by(models.Genre.genre_name)
    )
    result["genres"] = [
        {"genre_id": row.genre_id, "genre_name": row.genre_name}
        for row in session.execute(genre_statement)
    ]
    result["rating"] = session.scalar(
        select(func.get_movie_rating(movie_id))
    )
    return result


@router.get("/genres")
def get_genres(
    params: common.ListParams = Depends(),
    session: Session = Depends(get_session),
):
    return common.get_list(session, models.Genre, params)


@router.get("/subscription-types")
def get_subscription_types(
    params: common.ListParams = Depends(),
    session: Session = Depends(get_session),
):
    return common.get_list(session, models.SubscriptionType, params)


@router.get("/reviews")
def get_reviews(
    movie_id: int | None = Query(None, gt=0),
    params: common.ListParams = Depends(),
    session: Session = Depends(get_session),
):
    statement = select(models.Review)
    if movie_id is not None:
        statement = statement.where(models.Review.movie_id == movie_id)
    return common.get_list(session, models.Review, params, statement)

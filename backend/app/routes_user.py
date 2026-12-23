"""Личный кабинет. Все пользовательские выборки ограничены текущим user_id."""

from fastapi import APIRouter, Depends, HTTPException, Response
from sqlalchemy import select, text
from sqlalchemy.orm import Session

from app import common, models, schemas
from app.auth import get_current_user
from app.database import get_session

router = APIRouter(prefix="/my", tags=["user"])


def get_my_list(session, model, user, params):
    statement = select(model).where(model.user_id == user.user_id)
    return common.get_list(session, model, params, statement)



@router.get("/profile")
def get_profile(
    user: models.User = Depends(get_current_user),
    session: Session = Depends(get_session),
):
    profile = common.find(session, models.Profile, user.user_id)
    result = common.to_dict(profile)
    result["user_name"] = user.user_name
    result["user_email"] = user.user_email
    return result


@router.patch("/profile")
def update_profile(
    data: schemas.ProfileUpdate,
    user: models.User = Depends(get_current_user),
    session: Session = Depends(get_session),
):
    profile = common.find(session, models.Profile, user.user_id)
    values = data.model_dump(exclude_unset=True)
    if not values:
        return common.to_dict(profile)
    return common.update(session, profile, values)


@router.get("/history")
def my_history(
    params: common.ListParams = Depends(),
    user: models.User = Depends(get_current_user),
    session: Session = Depends(get_session),
):
    return get_my_list(session, models.History, user, params)


@router.post("/history", status_code=201)
def record_history(
    data: schemas.WatchData,
    user: models.User = Depends(get_current_user),
    session: Session = Depends(get_session),
):
    common.find(session, models.Movie, data.movie_id)
    result = session.execute(
        text(
            "SELECT record_watch(:user_id, :movie_id, "
            "COALESCE(:watched_at, NOW()))"
        ),
        {
            "user_id": user.user_id,
            "movie_id": data.movie_id,
            "watched_at": data.watched_at,
        },
    )
    history_id = result.scalar_one()
    session.commit()
    row = common.find(session, models.History, history_id)
    return common.to_dict(row)




@router.get("/favorites")
def my_favorites(
    params: common.ListParams = Depends(),
    user: models.User = Depends(get_current_user),
    session: Session = Depends(get_session),
):
    return get_my_list(session, models.Favorite, user, params)


@router.post("/favorites/{movie_id}", status_code=201)
def add_favorite(
    movie_id: int,
    user: models.User = Depends(get_current_user),
    session: Session = Depends(get_session),
):
    common.find(session, models.Movie, movie_id)
    favorite = models.Favorite(user_id=user.user_id, movie_id=movie_id)
    return common.create(session, favorite)


@router.delete("/favorites/{movie_id}", status_code=204)
def delete_favorite(
    movie_id: int,
    user: models.User = Depends(get_current_user),
    session: Session = Depends(get_session),
):
    key = (user.user_id, movie_id)
    favorite = session.get(models.Favorite, key)
    if favorite is None:
        raise HTTPException(404, "Запись не найдена")
    common.delete(session, favorite)
    return Response(status_code=204)


@router.get("/reviews")
def my_reviews(
    params: common.ListParams = Depends(),
    user: models.User = Depends(get_current_user),
    session: Session = Depends(get_session),
):
    return get_my_list(session, models.Review, user, params)


@router.post("/reviews/{movie_id}", status_code=201)
def add_review(
    movie_id: int,
    data: schemas.ReviewData,
    user: models.User = Depends(get_current_user),
    session: Session = Depends(get_session),
):
    # История просмотров не проверяется: отзыв можно оставить о просмотре
    # на другой площадке.
    common.find(session, models.Movie, movie_id)
    review = models.Review(
        user_id=user.user_id,
        movie_id=movie_id,
        **data.model_dump(),
    )
    return common.create(session, review)


@router.patch("/reviews/{review_id}")
def update_review(
    review_id: int,
    data: schemas.ReviewUpdate,
    user: models.User = Depends(get_current_user),
    session: Session = Depends(get_session),
):
    review = session.scalar(
        select(models.Review).where(
            models.Review.review_id == review_id,
            models.Review.user_id == user.user_id,
        )
    )
    if review is None:
        raise HTTPException(404, "Запись не найдена")
    return common.update(session, review, data.model_dump(exclude_unset=True))


@router.delete("/reviews/{review_id}", status_code=204)
def delete_review(
    review_id: int,
    user: models.User = Depends(get_current_user),
    session: Session = Depends(get_session),
):
    review = session.scalar(
        select(models.Review).where(
            models.Review.review_id == review_id,
            models.Review.user_id == user.user_id,
        )
    )
    if review is None:
        raise HTTPException(404, "Запись не найдена")
    common.delete(session, review)
    return Response(status_code=204)


@router.get("/subscriptions")
def my_subscriptions(
    params: common.ListParams = Depends(),
    user: models.User = Depends(get_current_user),
    session: Session = Depends(get_session),
):
    return get_my_list(session, models.Subscription, user, params)


@router.post("/subscriptions", status_code=201)
def buy_subscription(
    data: schemas.BuyData,
    user: models.User = Depends(get_current_user),
    session: Session = Depends(get_session),
):
    try:
        subscription_id = session.execute(
            text("SELECT buy_subscription(:user_id, :type_id, :months)"),
            {
                "user_id": user.user_id,
                "type_id": data.type_id,
                "months": data.months,
            },
        ).scalar_one()
        session.commit()
    except Exception:
        session.rollback()
        raise
    subscription = common.find(
        session,
        models.Subscription,
        subscription_id,
    )
    result = common.to_dict(subscription)
    purchase_statement = select(models.Purchase).where(
        models.Purchase.subscription_id == subscription_id
    )
    purchase = session.scalar(purchase_statement)
    result["purchase"] = common.to_dict(purchase) if purchase else None
    return result


@router.post("/subscriptions/{subscription_id}/cancel")
def cancel_subscription(
    subscription_id: int,
    data: schemas.CancelData,
    user: models.User = Depends(get_current_user),
    session: Session = Depends(get_session),
):
    try:
        session.execute(
            text(
                "SELECT cancel_subscription(:user_id, :subscription_id, :reason)"
            ),
            {
                "user_id": user.user_id,
                "subscription_id": subscription_id,
                "reason": data.reason,
            },
        )
        session.commit()
    except Exception:
        session.rollback()
        raise
    subscription = common.find(
        session,
        models.Subscription,
        subscription_id,
    )
    return common.to_dict(subscription)

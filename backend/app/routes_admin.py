"""Административные CRUD-операции и служебные действия."""

from fastapi import APIRouter, Depends, HTTPException, Response
from sqlalchemy import select, text
from sqlalchemy.orm import Session

from app import common, models, schemas
from app.auth import get_admin
from app.database import get_session
from app.security import hash_password

router = APIRouter(
    prefix="/admin",
    tags=["admin"],
    dependencies=[Depends(get_admin)],
)


def add_crud(app, name, model, create_schema, update_schema):
    """Добавляет простой CRUD для справочника или сущности каталога."""
    from fastapi import APIRouter as Router

    child = Router(
        prefix=f"/admin/{name}",
        tags=[f"admin: {name}"],
        dependencies=[Depends(get_admin)],
    )

    @child.get("")
    def read_all(
        params: common.ListParams = Depends(),
        session: Session = Depends(get_session),
    ):
        return common.get_list(session, model, params)

    @child.get("/{record_id}")
    def read_one(record_id: int, session: Session = Depends(get_session)):
        return common.to_dict(common.find(session, model, record_id))

    @child.post("", status_code=201)
    def create(
        data: create_schema,
        session: Session = Depends(get_session),
    ):
        row = model(**data.model_dump())
        return common.create(session, row)

    @child.patch("/{record_id}")
    def update(
        record_id: int,
        data: update_schema,
        session: Session = Depends(get_session),
    ):
        row = common.find(session, model, record_id)
        return common.update(
            session,
            row,
            data.model_dump(exclude_unset=True),
        )

    @child.delete("/{record_id}", status_code=204)
    def delete(record_id: int, session: Session = Depends(get_session)):
        common.delete(session, common.find(session, model, record_id))
        return Response(status_code=204)

    app.include_router(child)


@router.get("/users")
def list_users(
    params: common.ListParams = Depends(),
    session: Session = Depends(get_session),
):
    return common.get_list(session, models.User, params)


@router.patch("/users/{user_id}")
def update_user(
    user_id: int,
    data: schemas.UserAdminUpdate,
    session: Session = Depends(get_session),
):
    user = common.find(session, models.User, user_id)
    values = data.model_dump(exclude_unset=True)
    password = values.pop("password", None)
    if password is not None:
        values["password_hash"] = hash_password(password)
    return common.update(session, user, values)


@router.get("/subscriptions")
def list_subscriptions(
    params: common.ListParams = Depends(),
    session: Session = Depends(get_session),
):
    return common.get_list(session, models.Subscription, params)


@router.get("/purchases")
def list_purchases(
    params: common.ListParams = Depends(),
    session: Session = Depends(get_session),
):
    return common.get_list(session, models.Purchase, params)


@router.get("/history")
def list_history(
    params: common.ListParams = Depends(),
    session: Session = Depends(get_session),
):
    return common.get_list(session, models.History, params)


@router.get("/movie-genres")
def list_movie_genres(
    params: common.ListParams = Depends(),
    session: Session = Depends(get_session),
):
    return common.get_list(session, models.MovieGenre, params)


@router.post("/movie-genres", status_code=201)
def add_movie_genre(
    data: schemas.MovieGenreData,
    session: Session = Depends(get_session),
):
    common.find(session, models.Movie, data.movie_id)
    common.find(session, models.Genre, data.genre_id)
    relation = models.MovieGenre(**data.model_dump())
    return common.create(session, relation)


@router.delete("/movie-genres/{movie_id}/{genre_id}", status_code=204)
def delete_movie_genre(
    movie_id: int,
    genre_id: int,
    session: Session = Depends(get_session),
):
    relation = session.get(models.MovieGenre, (movie_id, genre_id))
    if relation is None:
        raise HTTPException(404, "Связь фильма и жанра не найдена")
    common.delete(session, relation)
    return Response(status_code=204)


@router.get("/audit-log")
def list_audit_log(
    limit: int = 20,
    offset: int = 0,
    session: Session = Depends(get_session),
):
    limit = max(1, min(limit, 100))
    offset = max(0, offset)
    statement = (
        select(models.AuditLog)
        .order_by(models.AuditLog.audit_id.desc())
        .limit(limit)
        .offset(offset)
    )
    return [common.to_dict(row) for row in session.scalars(statement)]


@router.post("/update-subscription-states")
def update_subscription_states(session: Session = Depends(get_session)):
    session.execute(text("CALL update_sub_states()"))
    session.commit()
    return {"detail": "Состояния подписок обновлены"}


@router.post("/refresh-monthly-revenue")
def refresh_monthly_revenue(session: Session = Depends(get_session)):
    session.execute(text("SELECT refresh_monthly_revenue()"))
    session.commit()
    return {"detail": "Материализованный отчёт обновлён"}

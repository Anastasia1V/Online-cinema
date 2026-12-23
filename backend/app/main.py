"""Точка входа FastAPI. Frontend обслуживается тем же приложением."""

from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app import models, schemas
from app import (
    routes_admin,
    routes_auth,
    routes_public,
    routes_reports,
    routes_user,
)
from app.crud import add_crud
from app.errors import add_error_handlers

app = FastAPI(
    title="Online-cinema API",
    description=(
        "Каталог фильмов, личный кабинет, подписки, отзывы "
        "и аналитические отчёты."
    ),
    version="1.0.0",
)
add_error_handlers(app)

static_folder = Path(__file__).parent / "static"
app.mount("/static", StaticFiles(directory=static_folder), name="static")


@app.get("/", include_in_schema=False)
def index():
    return FileResponse(static_folder / "index.html")


@app.get("/health", tags=["system"])
def health():
    return {"status": "ok"}


app.include_router(routes_auth.router)
app.include_router(routes_public.router)
app.include_router(routes_user.router)
app.include_router(routes_admin.router)
app.include_router(routes_reports.router)

add_crud(app, "movies", models.Movie, schemas.MovieCreate, schemas.MovieUpdate)
add_crud(app, "genres", models.Genre, schemas.GenreCreate, schemas.GenreUpdate)
add_crud(
    app,
    "subscription-types",
    models.SubscriptionType,
    schemas.SubscriptionTypeCreate,
    schemas.SubscriptionTypeUpdate,
)

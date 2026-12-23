"""Выполняет подготовленные SQL-отчёты из папки проекта."""

from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.auth import get_admin
from app.database import get_session

ROOT = Path(__file__).resolve().parents[2]
QUERY_FOLDER = ROOT / "SQL_and_analytical_functionality" / "queries"
router = APIRouter(
    prefix="/reports",
    tags=["reports"],
    dependencies=[Depends(get_admin)],
)


def get_report_sql(name: str) -> str:
    reports = {path.stem: path for path in QUERY_FOLDER.glob("*.sql")}
    path = reports.get(name)
    if path is None:
        raise HTTPException(404, "Отчёт не найден")
    query = path.read_text(encoding="utf-8").strip()
    return query.rstrip(";")


@router.get("")
def list_reports():
    return sorted(path.stem for path in QUERY_FOLDER.glob("*.sql"))


@router.get("/{name}")
def get_report(
    name: str,
    limit: int = Query(100, ge=1, le=1000),
    offset: int = Query(0, ge=0),
    session: Session = Depends(get_session),
):
    query = get_report_sql(name)
    statement = text(
        f"SELECT * FROM ({query}) AS report LIMIT :limit OFFSET :offset"
    )
    result = session.execute(statement, {"limit": limit, "offset": offset})
    return [dict(row) for row in result.mappings()]

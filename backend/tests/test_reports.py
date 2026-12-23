from datetime import date
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
QUERIES = ROOT / "SQL_and_analytical_functionality" / "queries"


def run_report(db, name):
    query = (QUERIES / f"{name}.sql").read_text(encoding="utf-8")
    cursor = db.execute(query)
    names = [column.name for column in cursor.description]
    return [dict(zip(names, row)) for row in cursor.fetchall()]


def test_popular_genres(db):
    rows = run_report(db, "03_popular_genres")
    assert len(rows) == 1
    assert rows[0]["genre_name"] == "Драма"
    assert rows[0]["views_count"] == 3
    assert rows[0]["viewers_count"] == 2
    assert rows[0]["total_minutes"] == 290


def test_top_movies_in_genre(db):
    rows = run_report(db, "07_top_movies_in_genre")
    result = [
        (row["movie_title"], row["views_count"], row["rank_position"])
        for row in rows
    ]
    assert result == [("A", 2, 1), ("B", 1, 2), ("C", 0, 1)]


def test_monthly_revenue(db):
    rows = run_report(db, "08_monthly_revenue_report")
    assert len(rows) == 3
    february = rows[-1]
    assert february["sale_month"] == date(2026, 2, 1)
    assert february["month_revenue"] == Decimal("100")
    assert february["month_change"] == Decimal("-200")
    assert february["total_revenue"] == Decimal("400")

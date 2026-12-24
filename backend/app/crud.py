# Реализация находится в routes_admin.py, чтобы зависимости администратора
# были видны рядом с остальными административными действиями.
from app.routes_admin import add_crud

__all__ = ["add_crud"]

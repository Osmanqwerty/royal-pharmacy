from fastapi import Header, HTTPException

from app.db import get_db_connection
from app.services.exceptions import ServiceError
from app.services.pharmacy_service import AuthService

ACTIVE_TOKENS: dict[str, int] = {}


def get_current_user(authorization: str | None = Header(default=None)) -> dict:
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(
            status_code=401,
            detail="Требуется авторизация (заголовок Authorization: Bearer <token>)",
        )

    token = authorization.removeprefix("Bearer ").strip()
    with get_db_connection() as conn:
        service = AuthService(conn, ACTIVE_TOKENS)
        try:
            return service.get_user_by_token(token)
        except ServiceError as exc:
            raise HTTPException(status_code=exc.status_code, detail=exc.message) from exc


def require_admin(authorization: str | None = Header(default=None)) -> dict:
    user = get_current_user(authorization)
    if user["role"] != "admin":
        raise HTTPException(status_code=403, detail="Доступ разрешён только администратору")
    return user

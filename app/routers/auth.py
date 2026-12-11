from fastapi import APIRouter, Depends, HTTPException

from app.db import get_db_connection
from app.routers.dependencies import ACTIVE_TOKENS, get_current_user
from app.schemas.pharmacy import (
    AuthResponse,
    LoginRequest,
    RegisterRequest,
    RegisterResponse,
    UserOut,
)
from app.services.exceptions import ServiceError
from app.services.pharmacy_service import AuthService

router = APIRouter(prefix="/auth", tags=["Auth"])


@router.post("/register", response_model=RegisterResponse)
def register(data: RegisterRequest):
    with get_db_connection() as conn:
        service = AuthService(conn, ACTIVE_TOKENS)
        try:
            user = service.register(data.username, data.password, data.admin_password)
            return {"status": "registered", "user": user}
        except ServiceError as exc:
            raise HTTPException(status_code=exc.status_code, detail=exc.message) from exc


@router.post("/login", response_model=AuthResponse)
def login(data: LoginRequest):
    with get_db_connection() as conn:
        service = AuthService(conn, ACTIVE_TOKENS)
        try:
            return service.login(data.username, data.password)
        except ServiceError as exc:
            raise HTTPException(status_code=exc.status_code, detail=exc.message) from exc


@router.get("/me", response_model=dict[str, UserOut])
def me(current_user: dict = Depends(get_current_user)):
    return {"user": current_user}

from fastapi import APIRouter, Depends, HTTPException, Query

from app.config import CATEGORIES
from app.db import get_db_connection
from app.routers.dependencies import require_admin
from app.schemas.pharmacy import (
    ClientCreate,
    ClientOut,
    RecommendationCreate,
    RecommendationResponse,
)
from app.services.exceptions import ServiceError
from app.services.pharmacy_service import PharmacyService

router = APIRouter(tags=["Pharmacy"])


@router.get("/categories")
def get_categories():
    return {"categories": CATEGORIES}


@router.get("/medicines")
def get_medicines(
    categories: list[str] | None = Query(default=None),
    evidence: str | None = Query(default=None),
):
    with get_db_connection() as conn:
        service = PharmacyService(conn)
        items = service.list_medicines(categories=categories, evidence=evidence)
        return {"count": len(items), "items": items}


@router.get("/suppliers")
def get_suppliers():
    with get_db_connection() as conn:
        service = PharmacyService(conn)
        items = service.list_suppliers()
        return {"count": len(items), "items": items}


@router.post("/clients", response_model=ClientOut)
def create_client(client: ClientCreate):
    with get_db_connection() as conn:
        service = PharmacyService(conn)
        try:
            return service.create_client(client.full_name, client.phone_or_note)
        except ServiceError as exc:
            raise HTTPException(status_code=exc.status_code, detail=exc.message) from exc


@router.delete("/clients/{client_id}")
def delete_client(
    client_id: int,
    _admin: dict = Depends(require_admin),
):
    with get_db_connection() as conn:
        service = PharmacyService(conn)
        try:
            service.delete_client(client_id)
            return {
                "status": "deleted",
                "deleted_client_id": client_id,
                "message": f"Клиент с ID {client_id} и его рекомендации удалены",
            }
        except ServiceError as exc:
            raise HTTPException(status_code=exc.status_code, detail=exc.message) from exc


@router.post("/recommendations", response_model=RecommendationResponse)
def create_recommendation(data: RecommendationCreate):
    with get_db_connection() as conn:
        service = PharmacyService(conn)
        try:
            return service.create_recommendation(
                data.client_id,
                data.categories,
                data.evidence,
            )
        except ServiceError as exc:
            raise HTTPException(status_code=exc.status_code, detail=exc.message) from exc


@router.get("/history")
def get_history(query: str = Query(..., min_length=1)):
    with get_db_connection() as conn:
        service = PharmacyService(conn)
        try:
            items = service.get_history(query)
            return {"count": len(items), "items": items}
        except ServiceError as exc:
            raise HTTPException(status_code=exc.status_code, detail=exc.message) from exc

import secrets
from fastapi import FastAPI, Header, HTTPException, Query
from pydantic import BaseModel

from db import (
    ADMIN_PASSWORD,
    CATEGORIES,
    authenticate_user_db,
    client_exists,
    connect_to_db,
    create_client_db,
    delete_client_db,
    find_medicines,
    get_history_rows,
    get_suppliers_rows,
    get_user_by_id_db,
    register_user_db,
    save_recommendation,
    short_tag,
)

app = FastAPI(title="Королевская Аптека Тайланд API")

ACTIVE_TOKENS: dict[str, int] = {}


class RegisterRequest(BaseModel):
    username: str
    password: str
    admin_password: str | None = None


class LoginRequest(BaseModel):
    username: str
    password: str


class ClientCreate(BaseModel):
    full_name: str
    phone_or_note: str | None = None


class RecommendationCreate(BaseModel):
    client_id: int
    categories: list[str]
    evidence: str | None = None


def get_current_user(authorization: str | None) -> dict:
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(
            status_code=401,
            detail="Требуется авторизация (заголовок Authorization: Bearer <token>)",
        )

    token = authorization.removeprefix("Bearer ").strip()
    user_id = ACTIVE_TOKENS.get(token)
    if not user_id:
        raise HTTPException(status_code=401, detail="Недействительный или истёкший токен")

    conn = connect_to_db()
    try:
        user = get_user_by_id_db(conn, user_id)
    finally:
        conn.close()

    if not user:
        ACTIVE_TOKENS.pop(token, None)
        raise HTTPException(status_code=401, detail="Пользователь не найден")

    return user


def require_admin(authorization: str | None) -> dict:
    user = get_current_user(authorization)
    if user["role"] != "admin":
        raise HTTPException(status_code=403, detail="Доступ разрешён только администратору")
    return user


@app.get("/")
def root():
    return {
        "project": "Королевская Аптека Тайланд",
        "database": "royal_pharmacy_2",
        "docs": "/docs",
    }


@app.post("/auth/register")
def api_register(data: RegisterRequest):
    role = "user"
    if data.admin_password is not None:
        if not ADMIN_PASSWORD or data.admin_password != ADMIN_PASSWORD:
            raise HTTPException(status_code=403, detail="Неверный пароль администратора")
        role = "admin"

    conn = connect_to_db()
    try:
        user = register_user_db(conn, data.username, data.password, role=role)
        return {
            "status": "registered",
            "user": user,
        }
    except ValueError as err:
        raise HTTPException(status_code=400, detail=str(err))
    finally:
        conn.close()


@app.post("/auth/login")
def api_login(data: LoginRequest):
    conn = connect_to_db()
    try:
        user = authenticate_user_db(conn, data.username, data.password)
    finally:
        conn.close()

    if not user:
        raise HTTPException(status_code=401, detail="Неверный логин или пароль")

    token = secrets.token_urlsafe(32)
    ACTIVE_TOKENS[token] = user["id"]
    return {
        "access_token": token,
        "token_type": "bearer",
        "user": user,
    }


@app.get("/auth/me")
def api_me(authorization: str | None = Header(default=None)):
    return {"user": get_current_user(authorization)}


@app.get("/categories")
def get_categories():
    return {"categories": CATEGORIES}


@app.get("/medicines")
def api_get_medicines(
    categories: list[str] | None = Query(default=None),
    evidence: str | None = Query(default=None),
):
    conn = connect_to_db(dict_cursor=True)
    try:
        sql = (
            "SELECT id, name, category, description, evidence_type FROM medicines "
            "WHERE 1=1 "
        )
        params = []
        if categories:
            sql += "AND category = ANY(%s) "
            params.append(categories)
        if evidence:
            sql += "AND evidence_type = %s "
            params.append(evidence)
        sql += "ORDER BY (evidence_type = 'Проверен наукой') DESC, category, id"

        cur = conn.cursor()
        cur.execute(sql, params)
        rows = cur.fetchall()
        cur.close()
        return {"count": len(rows), "items": rows}
    finally:
        conn.close()


@app.get("/suppliers")
def api_get_suppliers():
    conn = connect_to_db()
    try:
        rows = get_suppliers_rows(conn)
        items = [
            {
                "id": r[0],
                "name": r[1],
                "supplier_type": r[2],
                "address": r[3],
                "notes": r[4],
            }
            for r in rows
        ]
        return {"count": len(items), "items": items}
    finally:
        conn.close()


@app.post("/clients")
def api_create_client(client: ClientCreate):
    full_name = client.full_name.strip()
    if not full_name:
        raise HTTPException(status_code=400, detail="Имя клиента не может быть пустым")

    conn = connect_to_db()
    try:
        client_id = create_client_db(conn, full_name, client.phone_or_note)
        return {
            "id": client_id,
            "full_name": full_name,
            "phone_or_note": client.phone_or_note,
        }
    finally:
        conn.close()


@app.delete("/clients/{client_id}")
def api_delete_client(
    client_id: int,
    authorization: str | None = Header(default=None),
):
    require_admin(authorization)

    conn = connect_to_db()
    try:
        if not client_exists(conn, client_id):
            raise HTTPException(status_code=404, detail="Клиент с таким ID не найден")

        delete_client_db(conn, client_id)
        return {
            "status": "deleted",
            "deleted_client_id": client_id,
            "message": f"Клиент с ID {client_id} и его рекомендации удалены",
        }
    finally:
        conn.close()


@app.post("/recommendations")
def api_create_recommendation(data: RecommendationCreate):
    valid_categories = [c for c in data.categories if c in CATEGORIES]
    if not valid_categories:
        raise HTTPException(status_code=400, detail="Укажите хотя бы одну корректную категорию")

    conn = connect_to_db()
    try:
        if not client_exists(conn, data.client_id):
            raise HTTPException(status_code=404, detail="Клиент с таким ID не найден")

        rows = find_medicines(conn, valid_categories, data.evidence)
        if not rows:
            raise HTTPException(status_code=404, detail="Препараты по заданным условиям не найдены")

        rec_id = save_recommendation(conn, data.client_id, valid_categories, rows)
        return {
            "recommendation_id": rec_id,
            "client_id": data.client_id,
            "categories": valid_categories,
            "count": len(rows),
            "medicines": [
                {
                    "id": r[0],
                    "name": r[1],
                    "category": r[2],
                    "description": r[3],
                    "evidence_type": r[4],
                    "tag": short_tag(r[4]),
                }
                for r in rows
            ],
        }
    finally:
        conn.close()


@app.get("/history")
def api_get_history(query: str = Query(..., min_length=1)):
    conn = connect_to_db()
    try:
        rows = get_history_rows(conn, query)
        items = [
            {
                "client_id": r[0],
                "client_name": r[1],
                "recommendation_id": r[2],
                "recommendation_date": r[3],
                "medicine_number": r[4],
                "medicine_name": r[5],
                "medicine_category": r[6],
                "evidence_type": r[7],
                "tag": short_tag(r[7]),
            }
            for r in rows
        ]
        return {"count": len(items), "items": items}
    finally:
        conn.close()


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("Webapi:app", host="127.0.0.1", port=8000, reload=True)
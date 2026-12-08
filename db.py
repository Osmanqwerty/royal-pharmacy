import os
import psycopg2
import hashlib
import secrets
from dotenv import load_dotenv
from psycopg2.extras import RealDictCursor

load_dotenv()

CATEGORIES = [
    "Мужское здоровье и либидо",
    "Женское здоровье",
    "Простуда, кашель, насморк",
    "Печень и ЖКТ",
    "Почки",
    "Бронхолегочная система",
    "Сердце и давление",
    "Память и мозг",
    "Лимфа и детокс",
    "Ингаляторы",
    "Суставы и спина",
    "Иммунитет и тонус",
]

SCIENCE = "Проверен наукой"
TRADITIONAL = "Традиционный"

ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD", "")

DB_CONFIG = {
    "dbname": os.getenv("DB_NAME", "royal_pharmacy_2"),
    "user": os.getenv("DB_USER", "postgres"),
    "password": os.getenv("DB_PASSWORD", ""),
    "host": os.getenv("DB_HOST", "localhost"),
    "port": int(os.getenv("DB_PORT", "5432")),
}


def connect_to_db(dict_cursor: bool = False):
    kwargs = dict(DB_CONFIG)
    if dict_cursor:
        kwargs["cursor_factory"] = RealDictCursor
    return psycopg2.connect(**kwargs)


def short_tag(evidence: str) -> str:
    return "наука" if evidence == SCIENCE else "традиц."


def create_client_db(conn, full_name: str, phone_or_note: str | None = None) -> int:
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO clients (full_name, phone_or_note) VALUES (%s, %s) RETURNING id",
        (full_name.strip(), phone_or_note.strip() if phone_or_note else None),
    )
    client_id = cur.fetchone()[0]
    conn.commit()
    cur.close()
    return client_id


def client_exists(conn, client_id: int) -> bool:
    cur = conn.cursor()
    cur.execute("SELECT 1 FROM clients WHERE id = %s", (client_id,))
    exists = cur.fetchone() is not None
    cur.close()
    return exists


def delete_client_db(conn, client_id: int) -> bool:
    cur = conn.cursor()
    cur.execute("DELETE FROM clients WHERE id = %s RETURNING id", (client_id,))
    deleted = cur.fetchone() is not None
    conn.commit()
    cur.close()
    return deleted


def find_medicines(conn, categories: list[str], evidence: str | None = None):
    sql = (
        "SELECT id, name, category, description, evidence_type FROM medicines "
        "WHERE category = ANY(%s) "
    )
    params = [categories]
    if evidence is not None:
        sql += "AND evidence_type = %s "
        params.append(evidence)
    sql += "ORDER BY (evidence_type = 'Проверен наукой') DESC, category, id"

    cur = conn.cursor()
    cur.execute(sql, params)
    rows = cur.fetchall()
    cur.close()
    return rows


def save_recommendation(conn, client_id: int, categories: list[str], rows) -> int:
    categories_text = ", ".join(categories)
    medicines_text = "; ".join(
        f"№{row[0]} {row[1]} [{short_tag(row[4])}]" for row in rows
    )

    cur = conn.cursor()
    cur.execute(
        "INSERT INTO recommendations (client_id, selected_category, recommended_medicines) "
        "VALUES (%s, %s, %s) RETURNING id",
        (client_id, categories_text, medicines_text),
    )
    recommendation_id = cur.fetchone()[0]

    for row in rows:
        cur.execute(
            "INSERT INTO recommendation_items (recommendation_id, medicine_id) VALUES (%s, %s)",
            (recommendation_id, row[0]),
        )

    conn.commit()
    cur.close()
    return recommendation_id


def get_history_rows(conn, query: str):
    sql = (
        "SELECT client_id, client_name, recommendation_id, recommendation_date, "
        "medicine_number, medicine_name, medicine_category, evidence_type "
        "FROM recommendation_history "
    )
    order = (
        "ORDER BY recommendation_id, (evidence_type = 'Проверен наукой') DESC, "
        "medicine_category, medicine_number"
    )

    cur = conn.cursor()
    q = query.strip()
    if q.isdigit():
        cur.execute(sql + "WHERE client_id = %s " + order, (int(q),))
    else:
        cur.execute(sql + "WHERE client_name ILIKE %s " + order, (f"%{q}%",))
    rows = cur.fetchall()
    cur.close()
    return rows


def get_suppliers_rows(conn):
    cur = conn.cursor()
    cur.execute("SELECT id, name, supplier_type, address, notes FROM suppliers ORDER BY id")
    rows = cur.fetchall()
    cur.close()
    return rows


def hash_password(password: str) -> str:
    salt = secrets.token_hex(16)
    dk = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt.encode("utf-8"), 100_000)
    return f"{salt}${dk.hex()}"


def verify_password(password: str, stored_hash: str) -> bool:
    try:
        salt, hex_hash = stored_hash.split("$", 1)
    except ValueError:
        return False
    dk = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt.encode("utf-8"), 100_000)
    return secrets.compare_digest(dk.hex(), hex_hash)


def register_user_db(conn, username: str, password: str, role: str = "user") -> dict:
    clean_username = username.strip()
    if len(clean_username) < 3:
        raise ValueError("Логин должен быть не короче 3 символов")
    if len(password) < 4:
        raise ValueError("Пароль должен быть не короче 4 символов")
    if role not in ("user", "admin"):
        raise ValueError("Недопустимая роль")

    cur = conn.cursor()
    cur.execute("SELECT 1 FROM users WHERE username = %s", (clean_username,))
    if cur.fetchone() is not None:
        cur.close()
        raise ValueError("Пользователь с таким логином уже существует")

    pwd_hash = hash_password(password)
    cur.execute(
        "INSERT INTO users (username, password_hash, role) VALUES (%s, %s, %s) RETURNING id, username, role",
        (clean_username, pwd_hash, role),
    )
    row = cur.fetchone()
    conn.commit()
    cur.close()
    return {"id": row[0], "username": row[1], "role": row[2]}


def authenticate_user_db(conn, username: str, password: str) -> dict | None:
    cur = conn.cursor()
    cur.execute(
        "SELECT id, username, password_hash, role FROM users WHERE username = %s",
        (username.strip(),),
    )
    row = cur.fetchone()
    cur.close()
    if row is None:
        return None
    if not verify_password(password, row[2]):
        return None
    return {"id": row[0], "username": row[1], "role": row[3]}


def get_user_by_id_db(conn, user_id: int) -> dict | None:
    cur = conn.cursor()
    cur.execute("SELECT id, username, role FROM users WHERE id = %s", (user_id,))
    row = cur.fetchone()
    cur.close()
    if row is None:
        return None
    return {"id": row[0], "username": row[1], "role": row[2]}
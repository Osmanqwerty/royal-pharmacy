from psycopg2.extensions import connection as PgConnection
from app.utils.security import short_tag


class UserRepository:
    def __init__(self, conn: PgConnection) -> None:
        self.conn = conn

    def exists_by_username(self, username: str) -> bool:
        with self.conn.cursor() as cur:
            cur.execute("SELECT 1 FROM users WHERE username = %s", (username,))
            return cur.fetchone() is not None

    def create(self, username: str, password_hash: str, role: str = "user") -> dict:
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO users (username, password_hash, role) "
                "VALUES (%s, %s, %s) RETURNING id, username, role",
                (username, password_hash, role),
            )
            row = cur.fetchone()
        self.conn.commit()
        return {"id": row[0], "username": row[1], "role": row[2]}

    def get_by_username(self, username: str) -> dict | None:
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT id, username, password_hash, role FROM users WHERE username = %s",
                (username,),
            )
            row = cur.fetchone()
        if row is None:
            return None
        return {
            "id": row[0],
            "username": row[1],
            "password_hash": row[2],
            "role": row[3],
        }

    def get_by_id(self, user_id: int) -> dict | None:
        with self.conn.cursor() as cur:
            cur.execute("SELECT id, username, role FROM users WHERE id = %s", (user_id,))
            row = cur.fetchone()
        if row is None:
            return None
        return {"id": row[0], "username": row[1], "role": row[2]}


class ClientRepository:
    def __init__(self, conn: PgConnection) -> None:
        self.conn = conn

    def create(self, full_name: str, phone_or_note: str | None = None) -> int:
        clean_note = phone_or_note.strip() if phone_or_note else None
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO clients (full_name, phone_or_note) VALUES (%s, %s) RETURNING id",
                (full_name.strip(), clean_note),
            )
            client_id = cur.fetchone()[0]
        self.conn.commit()
        return client_id

    def exists(self, client_id: int) -> bool:
        with self.conn.cursor() as cur:
            cur.execute("SELECT 1 FROM clients WHERE id = %s", (client_id,))
            return cur.fetchone() is not None

    def delete(self, client_id: int) -> bool:
        with self.conn.cursor() as cur:
            cur.execute("DELETE FROM clients WHERE id = %s RETURNING id", (client_id,))
            deleted = cur.fetchone() is not None
        self.conn.commit()
        return deleted


class MedicineRepository:
    def __init__(self, conn: PgConnection) -> None:
        self.conn = conn

    def find(
        self,
        categories: list[str] | None = None,
        evidence: str | None = None,
    ) -> list[dict]:
        sql = (
            "SELECT id, name, category, description, evidence_type "
            "FROM medicines WHERE 1=1 "
        )
        params: list = []
        if categories:
            sql += "AND category = ANY(%s) "
            params.append(categories)
        if evidence:
            sql += "AND evidence_type = %s "
            params.append(evidence)
        sql += "ORDER BY (evidence_type = 'Проверен наукой') DESC, category, id"

        with self.conn.cursor() as cur:
            cur.execute(sql, params)
            rows = cur.fetchall()

        return [
            {
                "id": row[0],
                "name": row[1],
                "category": row[2],
                "description": row[3],
                "evidence_type": row[4],
                "tag": short_tag(row[4]),
            }
            for row in rows
        ]


class RecommendationRepository:
    def __init__(self, conn: PgConnection) -> None:
        self.conn = conn

    def save(self, client_id: int, categories: list[str], medicines: list[dict]) -> int:
        categories_text = ", ".join(categories)
        medicines_text = "; ".join(
            f"№{med['id']} {med['name']} [{med['tag']}]" for med in medicines
        )

        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO recommendations (client_id, selected_category, recommended_medicines) "
                "VALUES (%s, %s, %s) RETURNING id",
                (client_id, categories_text, medicines_text),
            )
            recommendation_id = cur.fetchone()[0]

            for med in medicines:
                cur.execute(
                    "INSERT INTO recommendation_items (recommendation_id, medicine_id) "
                    "VALUES (%s, %s)",
                    (recommendation_id, med["id"]),
                )

        self.conn.commit()
        return recommendation_id

    def get_history(self, query: str) -> list[dict]:
        sql = (
            "SELECT client_id, client_name, recommendation_id, recommendation_date, "
            "medicine_number, medicine_name, medicine_category, evidence_type "
            "FROM recommendation_history "
        )
        order = (
            "ORDER BY recommendation_id, (evidence_type = 'Проверен наукой') DESC, "
            "medicine_category, medicine_number"
        )
        clean_query = query.strip()

        with self.conn.cursor() as cur:
            if clean_query.isdigit():
                cur.execute(sql + "WHERE client_id = %s " + order, (int(clean_query),))
            else:
                cur.execute(sql + "WHERE client_name ILIKE %s " + order, (f"%{clean_query}%",))
            rows = cur.fetchall()

        return [
            {
                "client_id": row[0],
                "client_name": row[1],
                "recommendation_id": row[2],
                "recommendation_date": row[3],
                "medicine_number": row[4],
                "medicine_name": row[5],
                "medicine_category": row[6],
                "evidence_type": row[7],
                "tag": short_tag(row[7]),
            }
            for row in rows
        ]


class SupplierRepository:
    def __init__(self, conn: PgConnection) -> None:
        self.conn = conn

    def get_all(self) -> list[dict]:
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT id, name, supplier_type, address, notes FROM suppliers ORDER BY id"
            )
            rows = cur.fetchall()

        return [
            {
                "id": row[0],
                "name": row[1],
                "supplier_type": row[2],
                "address": row[3],
                "notes": row[4],
            }
            for row in rows
        ]

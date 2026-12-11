from psycopg2.extensions import connection as PgConnection

from app.config import CATEGORIES, settings
from app.models.repositories import (
    ClientRepository,
    MedicineRepository,
    RecommendationRepository,
    SupplierRepository,
    UserRepository,
)
from app.services.exceptions import (
    ForbiddenError,
    NotFoundError,
    ServiceError,
    UnauthorizedError,
)
from app.utils.security import generate_access_token, hash_password, verify_password

MIN_USERNAME_LENGTH = 3
MIN_PASSWORD_LENGTH = 4
ALLOWED_ROLES = ("user", "admin")


class AuthService:
    def __init__(self, conn: PgConnection, active_tokens: dict[str, int]) -> None:
        self.users = UserRepository(conn)
        self.active_tokens = active_tokens

    def register(
        self,
        username: str,
        password: str,
        admin_password: str | None = None,
    ) -> dict:
        role = "user"
        if admin_password is not None:
            if not settings.admin_password or admin_password != settings.admin_password:
                raise ForbiddenError("Неверный пароль администратора")
            role = "admin"

        clean_username = username.strip()
        if len(clean_username) < MIN_USERNAME_LENGTH:
            raise ServiceError(f"Логин должен быть не короче {MIN_USERNAME_LENGTH} символов")
        if len(password) < MIN_PASSWORD_LENGTH:
            raise ServiceError(f"Пароль должен быть не короче {MIN_PASSWORD_LENGTH} символов")
        if role not in ALLOWED_ROLES:
            raise ServiceError("Недопустимая роль")

        if self.users.exists_by_username(clean_username):
            raise ServiceError("Пользователь с таким логином уже существует")

        password_hash = hash_password(password)
        return self.users.create(clean_username, password_hash, role=role)

    def login(self, username: str, password: str) -> dict:
        user_record = self.users.get_by_username(username.strip())
        if user_record is None or not verify_password(password, user_record["password_hash"]):
            raise UnauthorizedError("Неверный логин или пароль")

        token = generate_access_token()
        self.active_tokens[token] = user_record["id"]
        return {
            "access_token": token,
            "token_type": "bearer",
            "user": {
                "id": user_record["id"],
                "username": user_record["username"],
                "role": user_record["role"],
            },
        }

    def get_user_by_token(self, token: str) -> dict:
        user_id = self.active_tokens.get(token)
        if not user_id:
            raise UnauthorizedError("Недействительный или истёкший токен")

        user = self.users.get_by_id(user_id)
        if user is None:
            self.active_tokens.pop(token, None)
            raise UnauthorizedError("Пользователь не найден")
        return user


class PharmacyService:
    def __init__(self, conn: PgConnection) -> None:
        self.clients = ClientRepository(conn)
        self.medicines = MedicineRepository(conn)
        self.recommendations = RecommendationRepository(conn)
        self.suppliers = SupplierRepository(conn)

    def list_medicines(
        self,
        categories: list[str] | None = None,
        evidence: str | None = None,
    ) -> list[dict]:
        return self.medicines.find(categories=categories, evidence=evidence)

    def list_suppliers(self) -> list[dict]:
        return self.suppliers.get_all()

    def create_client(self, full_name: str, phone_or_note: str | None = None) -> dict:
        clean_name = full_name.strip()
        if not clean_name:
            raise ServiceError("Имя клиента не может быть пустым")
        client_id = self.clients.create(clean_name, phone_or_note)
        return {
            "id": client_id,
            "full_name": clean_name,
            "phone_or_note": phone_or_note.strip() if phone_or_note else None,
        }

    def delete_client(self, client_id: int) -> None:
        if not self.clients.exists(client_id):
            raise NotFoundError("Клиент с таким ID не найден")
        self.clients.delete(client_id)

    def create_recommendation(
        self,
        client_id: int,
        categories: list[str],
        evidence: str | None = None,
    ) -> dict:
        valid_categories = [cat for cat in categories if cat in CATEGORIES]
        if not valid_categories:
            raise ServiceError("Укажите хотя бы одну корректную категорию")

        if not self.clients.exists(client_id):
            raise NotFoundError("Клиент с таким ID не найден")

        medicines = self.medicines.find(valid_categories, evidence)
        if not medicines:
            raise NotFoundError("Препараты по заданным условиям не найдены")

        rec_id = self.recommendations.save(client_id, valid_categories, medicines)
        return {
            "recommendation_id": rec_id,
            "client_id": client_id,
            "categories": valid_categories,
            "count": len(medicines),
            "medicines": medicines,
        }

    def get_history(self, query: str) -> list[dict]:
        clean_query = query.strip()
        if not clean_query:
            raise ServiceError("Запрос для поиска не может быть пустым")
        return self.recommendations.get_history(clean_query)

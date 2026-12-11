import os
from dataclasses import dataclass
from dotenv import load_dotenv

load_dotenv()

CATEGORIES: list[str] = [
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

SCIENCE_LABEL = "Проверен наукой"
TRADITIONAL_LABEL = "Традиционный"


@dataclass(frozen=True)
class Settings:
    db_name: str = os.getenv("DB_NAME", "royal_pharmacy_2")
    db_user: str = os.getenv("DB_USER", "postgres")
    db_password: str = os.getenv("DB_PASSWORD", "postgres")
    db_host: str = os.getenv("DB_HOST", "127.0.0.1")
    db_port: int = int(os.getenv("DB_PORT", "5432"))
    admin_password: str = os.getenv("ADMIN_PASSWORD", "Osman 2026")
    api_base_url: str = os.getenv("API_BASE_URL", "http://127.0.0.1:8000")

    @property
    def db_config(self) -> dict[str, str | int]:
        return {
            "dbname": self.db_name,
            "user": self.db_user,
            "password": self.db_password,
            "host": self.db_host,
            "port": self.db_port,
        }


settings = Settings()

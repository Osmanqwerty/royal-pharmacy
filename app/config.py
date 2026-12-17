import os
from dataclasses import dataclass
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")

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


def _require_env(name: str) -> str:
    value = os.getenv(name)
    if not value:
        raise RuntimeError(f"Не задана обязательная переменная окружения {name} в файле .env")
    return value


@dataclass(frozen=True)
class Settings:
    db_name: str
    db_user: str
    db_password: str
    db_host: str
    db_port: int
    admin_password: str
    api_base_url: str

    @classmethod
    def from_env(cls) -> "Settings":
        return cls(
            db_name=os.getenv("DB_NAME", "royal_pharmacy_2"),
            db_user=os.getenv("DB_USER", "postgres"),
            db_password=_require_env("DB_PASSWORD"),
            db_host=os.getenv("DB_HOST", "127.0.0.1"),
            db_port=int(os.getenv("DB_PORT", "5432")),
            admin_password=_require_env("ADMIN_PASSWORD"),
            api_base_url=os.getenv("API_BASE_URL", "http://127.0.0.1:8000"),
        )

    @property
    def db_config(self) -> dict[str, str | int]:
        return {
            "dbname": self.db_name,
            "user": self.db_user,
            "password": self.db_password,
            "host": self.db_host,
            "port": self.db_port,
        }


settings = Settings.from_env()
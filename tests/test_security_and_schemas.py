import pytest
from pydantic import ValidationError

from app.schemas.pharmacy import ClientCreate, RegisterRequest
from app.utils.security import hash_password, short_tag, verify_password


def test_password_hashing_and_verification():
    hashed = hash_password("secret123")
    assert "$" in hashed
    assert verify_password("secret123", hashed) is True
    assert verify_password("wrong", hashed) is False


def test_short_tag():
    assert short_tag("Проверен наукой") == "наука"
    assert short_tag("Традиционный") == "традиц."


def test_register_schema_validation():
    with pytest.raises(ValidationError):
        RegisterRequest(username="ab", password="123")


def test_client_create_schema_validation():
    client = ClientCreate(full_name="Иван Петров", phone_or_note="+77001112233")
    assert client.full_name == "Иван Петров"

import hashlib
import secrets

from app.config import SCIENCE_LABEL

HASH_ITERATIONS = 100_000
SALT_BYTES = 16
TOKEN_BYTES = 32


def short_tag(evidence: str) -> str:
    return "наука" if evidence == SCIENCE_LABEL else "традиц."


def hash_password(password: str) -> str:
    salt = secrets.token_hex(SALT_BYTES)
    dk = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt.encode("utf-8"),
        HASH_ITERATIONS,
    )
    return f"{salt}${dk.hex()}"


def verify_password(password: str, stored_hash: str) -> bool:
    try:
        salt, hex_hash = stored_hash.split("$", 1)
    except ValueError:
        return False

    dk = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt.encode("utf-8"),
        HASH_ITERATIONS,
    )
    return secrets.compare_digest(dk.hex(), hex_hash)


def generate_access_token() -> str:
    return secrets.token_urlsafe(TOKEN_BYTES)

import hashlib
import hmac
import secrets
from datetime import datetime, timedelta, timezone

import jwt

from app.core.config import settings

ALGORITHM = "pbkdf2_sha256"
ITERATIONS = 600_000
SALT_BYTES = 16


def hash_password(password: str) -> str:
    salt = secrets.token_bytes(SALT_BYTES)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, ITERATIONS)
    return f"{ALGORITHM}${ITERATIONS}${salt.hex()}${digest.hex()}"


def verify_password(plain: str, stored: str) -> bool:
    try:
        algorithm, cost, salt_hex, digest_hex = stored.split("$")
        iterations = int(cost)
        salt, expected = bytes.fromhex(salt_hex), bytes.fromhex(digest_hex)
        # Refuser les formats incohérents avant de calculer.
        if algorithm != ALGORITHM or not 0 < iterations <= 10_000_000:
            return False
        if len(salt) != SALT_BYTES or len(expected) != 32:
            return False
        actual = hashlib.pbkdf2_hmac("sha256", plain.encode(), salt, iterations)
        return hmac.compare_digest(actual, expected)
    except (ValueError, TypeError, AttributeError, OverflowError):
        return False


def create_access_token(user_id: int) -> str:
    now = datetime.now(timezone.utc)
    return jwt.encode(
        {
            "sub": str(user_id),
            "iat": now,
            "exp": now + timedelta(minutes=settings.jwt_expire_minutes),
        },
        settings.jwt_secret,
        algorithm="HS256",
    )


def decode_access_token(token: str) -> int:
    payload = jwt.decode(
        token, settings.jwt_secret, algorithms=["HS256"], options={"require": ["sub", "iat", "exp"]}
    )
    subject = payload["sub"]
    if not isinstance(subject, str) or not subject.isascii() or not subject.isdecimal():
        raise jwt.InvalidTokenError("Sujet invalide")
    if len(subject) > 10 or not 0 < int(subject) <= 2_147_483_647:
        raise jwt.InvalidTokenError("Sujet invalide")
    return int(subject)

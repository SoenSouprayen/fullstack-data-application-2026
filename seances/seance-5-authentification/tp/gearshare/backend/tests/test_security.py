import hashlib
import secrets

import pytest

from app.core import security


def test_unique_salts():
    a = security.hash_password("mot-de-passe-identique")
    b = security.hash_password("mot-de-passe-identique")
    assert a != b
    algorithm, cost, salt, digest = a.split("$")
    assert algorithm == "pbkdf2_sha256" and cost == "600000"
    assert len(bytes.fromhex(salt)) == 16 and len(bytes.fromhex(digest)) == 32


def test_password_verification():
    stored = security.hash_password("mot-de-passe-correct")
    assert security.verify_password("mot-de-passe-correct", stored)
    assert not security.verify_password("autre-mot-de-passe", stored)


@pytest.mark.parametrize(
    "stored",
    [
        "x",
        "",
        None,
        "a$b$c$d",
        "pbkdf2_sha256$0$00$00",
        "pbkdf2_sha256$-1$00$00",
        "pbkdf2_sha256$99999999999999$00$00",
    ],
)
def test_malformed_hash_never_raises(stored):
    assert security.verify_password("un-mot-de-passe", stored) is False


def test_cost_read_from_stored_hash():
    salt = secrets.token_bytes(16)
    digest = hashlib.pbkdf2_hmac("sha256", b"password-test", salt, 1000)
    stored = f"pbkdf2_sha256$1000${salt.hex()}${digest.hex()}"
    assert security.verify_password("password-test", stored)

from datetime import datetime, timedelta, timezone

import jwt
import pytest
from sqlalchemy import select

from app.core.config import settings
from app.core.security import create_access_token, hash_password, verify_password
from app.models import User

DATA = {"email": "nouveau@esiee.fr", "password": "motdepasse-alice", "display_name": "Alice"}


def test_register_and_duplicate(client, db):
    response = client.post("/auth/register", json=DATA)
    assert response.status_code == 201
    assert set(response.json()) == {"id", "email", "display_name"}
    user = db.scalar(select(User).where(User.email == DATA["email"]))
    assert user.password_hash != DATA["password"]
    assert verify_password(DATA["password"], user.password_hash)
    assert (
        client.post("/auth/register", json={**DATA, "email": "NOUVEAU@ESIEE.FR"}).status_code == 409
    )


@pytest.mark.parametrize(
    "change",
    [
        {"email": "pas-un-email"},
        {"password": "1234"},
        {"password": "x" * 200},
        {"display_name": "A"},
    ],
)
def test_register_validation(client, change):
    response = client.post("/auth/register", json={**DATA, **change})
    assert response.status_code == 422
    assert '"input"' not in response.text
    assert DATA["password"] not in response.text


@pytest.mark.parametrize(
    "email,password",
    [("alice@esiee.fr", "mauvais-mot-de-passe"), ("absent@esiee.fr", "motdepasse-alice")],
)
def test_login_same_failure(client, db, alice, email, password):
    alice.password_hash = hash_password("motdepasse-alice")
    db.flush()
    response = client.post("/auth/login", data={"username": email, "password": password})
    assert response.status_code == 401
    assert response.json() == {"detail": "Email ou mot de passe incorrect"}
    assert response.headers["www-authenticate"] == "Bearer"


def test_login_and_me(client, db, alice):
    alice.password_hash = hash_password("motdepasse-alice")
    db.flush()
    response = client.post(
        "/auth/login", data={"username": alice.email, "password": "motdepasse-alice"}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["expires_in"] == 3600 and data["token_type"] == "bearer"
    claims = jwt.decode(data["access_token"], settings.jwt_secret, algorithms=["HS256"])
    assert set(claims) == {"sub", "iat", "exp"}
    assert claims["sub"] == str(alice.id) and claims["exp"] - claims["iat"] == 3600
    me = client.get("/auth/me", headers={"Authorization": f"Bearer {data['access_token']}"})
    assert me.status_code == 200 and me.json()["id"] == alice.id
    assert "password_hash" not in me.json()


def test_demo_malformed_password_gives_401(client, alice):
    assert (
        client.post(
            "/auth/login", data={"username": alice.email, "password": "nimportequoi"}
        ).status_code
        == 401
    )


@pytest.mark.parametrize(
    "kind",
    [
        "absent",
        "malforme",
        "expire",
        "mauvaise_signature",
        "sans_exp",
        "sans_iat",
        "sans_sub",
        "sub_entier",
        "sub_geant",
        "sub_negatif",
        "autre_algo",
    ],
)
def test_uniform_401(client, alice, kind):
    now = datetime.now(timezone.utc)
    claims = {"sub": str(alice.id), "iat": now, "exp": now + timedelta(minutes=5)}
    secret, algorithm = settings.jwt_secret, "HS256"
    if kind == "expire":
        claims["exp"] = now - timedelta(seconds=1)
    if kind == "mauvaise_signature":
        secret = "autre-secret-de-test-uniquement-32octets"
    if kind.startswith("sans_"):
        claims.pop(kind.removeprefix("sans_"))
    if kind == "sub_entier":
        claims["sub"] = alice.id
    if kind == "sub_geant":
        claims["sub"] = "9" * 100
    if kind == "sub_negatif":
        claims["sub"] = "-1"
    if kind == "autre_algo":
        algorithm = "HS384"
    token = jwt.encode(claims, secret, algorithm=algorithm)
    if kind == "malforme":
        token = "nimportequoi"
    headers = {} if kind == "absent" else {"Authorization": f"Bearer {token}"}
    response = client.get("/auth/me", headers=headers)
    assert response.status_code == 401
    assert response.json() == {"detail": "Identifiants invalides"}
    assert response.headers["www-authenticate"] == "Bearer"


def test_deleted_user(client, db, carol):
    token = create_access_token(carol.id)
    db.delete(carol)
    db.flush()
    response = client.get("/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 401
    assert response.json() == {"detail": "Identifiants invalides"}


def test_clients_are_distinct(client, client_alice, client_bob, alice, bob):
    assert client is not client_alice and client_alice is not client_bob
    assert client_alice.get("/auth/me").json()["id"] == alice.id
    assert client_bob.get("/auth/me").json()["id"] == bob.id
    assert client.get("/auth/me").status_code == 401

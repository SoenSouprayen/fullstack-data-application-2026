from unittest.mock import Mock

import httpx
import pytest

from app.api_client import ApiError, api_client
from app.auth import safe_next

LOGIN = {"email": "alice@esiee.fr", "password": "un-mot-de-passe-de-test"}


def test_cookie_connexion(client, monkeypatch):
    login = Mock(return_value={"access_token": "jeton-test", "expires_in": 3600})
    monkeypatch.setattr(api_client, "login", login)
    response = client.post(
        "/connexion", data={**LOGIN, "suivant": "/items/1"}, follow_redirects=False
    )
    assert response.status_code == 303
    assert response.headers["location"] == "/items/1"
    cookie = response.headers["set-cookie"]
    assert "HttpOnly" in cookie and "SameSite=lax" in cookie
    assert "Max-Age=3600" in cookie and "Secure" not in cookie


@pytest.mark.parametrize(
    "route,method,status",
    [
        ("/connexion", "login", 401),
        ("/inscription", "register", 409),
    ],
)
def test_erreur_sans_mot_de_passe(client, monkeypatch, route, method, status):
    monkeypatch.setattr(api_client, method, Mock(side_effect=ApiError(status, "Erreur de saisie")))
    response = client.post(route, data={**LOGIN, "display_name": "Alice"})
    assert response.status_code == status
    assert LOGIN["email"] in response.text
    assert LOGIN["password"] not in response.text


def test_inscription(client, monkeypatch):
    monkeypatch.setattr(api_client, "register", Mock(return_value={"id": 1}))
    response = client.post(
        "/inscription", data={**LOGIN, "display_name": "Alice"}, follow_redirects=False
    )
    assert response.status_code == 303
    assert response.headers["location"] == "/connexion?inscription=ok"


@pytest.mark.parametrize(
    "url",
    [
        "https://example.com",
        "//example.com",
        "%2f%2fexample.com",
        "https://[",
        "/\\example.com",
        "/items%0d%0aLocation:evil",
        "javascript:alert(1)",
    ],
)
def test_retour_interne(client, monkeypatch, url):
    assert safe_next(url) == "/items"
    assert safe_next("/items/42") == "/items/42"
    monkeypatch.setattr(
        api_client, "login", Mock(return_value={"access_token": "t", "expires_in": 3600})
    )
    response = client.post("/connexion", data={**LOGIN, "suivant": url}, follow_redirects=False)
    assert response.headers["location"] == "/items"


def test_expiration(client, monkeypatch):
    client.cookies.set("access_token", "expire")
    monkeypatch.setattr(
        api_client, "create_reservation", Mock(side_effect=ApiError(401, "Session expirée"))
    )
    response = client.post("/items/1/reservations", follow_redirects=False)
    assert response.status_code == 303
    assert response.headers["location"] == "/connexion?suivant=%2Fitems%2F1"
    assert "Max-Age=0" in response.headers["set-cookie"]


def test_deconnexion_par_post(client):
    assert client.get("/deconnexion").status_code == 405
    response = client.post("/deconnexion", follow_redirects=False)
    assert response.status_code == 303
    assert "Max-Age=0" in response.headers["set-cookie"]


def test_isolation_des_jetons(monkeypatch):
    request = Mock(return_value=httpx.Response(200, json={"id": 1}))
    monkeypatch.setattr(api_client._http, "request", request)
    for token in ["alice", "bob", None]:
        api_client.create_item({"titre": "Perceuse"}, token=token)
    headers = [call.kwargs["headers"].get("Authorization") for call in request.call_args_list]
    assert headers == ["Bearer alice", "Bearer bob", None]

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.routers import items, reservations


@pytest.fixture
def client():
    items.FAKE_DB.clear()
    reservations.FAKE_DB.clear()
    with TestClient(app) as client:
        yield client
    items.FAKE_DB.clear()
    reservations.FAKE_DB.clear()


@pytest.fixture
def item_velo(client):
    response = client.post(
        "/items",
        json={
            "titre": "Vélo de ville",
            "description": "Avec panier",
            "tarif_jour": 10,
        },
    )
    assert response.status_code == 201
    return response.json()


@pytest.fixture
def reservation_active(client, item_velo):
    response = client.post(
        "/reservations",
        json={
            "item_id": item_velo["id"],
            "date_debut": "2026-10-10",
            "date_fin": "2026-10-15",
        },
    )
    assert response.status_code == 201
    return response.json()

import os
from unittest.mock import Mock

import pytest
from fastapi.testclient import TestClient

os.environ.setdefault("API_BASE_URL", "http://backend:8000")
os.environ.setdefault("COOKIE_SECURE", "false")

from app.api_client import api_client
from app.main import app


@pytest.fixture
def client(monkeypatch):
    categories = [
        "Informatique", "Électronique", "Audiovisuel", "Outillage", "Matériel de laboratoire", "Autres"
    ]
    monkeypatch.setattr(api_client, "categories", Mock(return_value=categories))
    with TestClient(app) as client:
        yield client


@pytest.fixture
def item():
    return {
        "id": 1,
        "owner_id": 2,
        "titre": "<b>Test XSS</b>",
        "categorie": "Outillage",
        "description": None,
        "tarif_jour": "8.50",
        "disponible": True,
    }


@pytest.fixture
def detail(monkeypatch, item):
    monkeypatch.setattr(api_client, "get_item", Mock(return_value=item))
    monkeypatch.setattr(api_client, "list_reservations", Mock(return_value=[]))
    return item

import os
from unittest.mock import Mock

import pytest
from fastapi.testclient import TestClient

os.environ.setdefault("API_BASE_URL", "http://backend:8000")
os.environ.setdefault("COOKIE_SECURE", "false")

from app.api_client import api_client
from app.main import app


@pytest.fixture
def client():
    with TestClient(app) as client:
        yield client


@pytest.fixture
def item():
    return {
        "id": 1,
        "owner_id": 2,
        "titre": "<b>Test XSS</b>",
        "description": None,
        "tarif_jour": "8.50",
        "disponible": True,
    }


@pytest.fixture
def detail(monkeypatch, item):
    monkeypatch.setattr(api_client, "get_item", Mock(return_value=item))
    monkeypatch.setattr(api_client, "list_reservations", Mock(return_value=[]))
    return item

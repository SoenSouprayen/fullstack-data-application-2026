import pytest
from sqlalchemy import func, select

from app.models import Reservation


def payload(item, users, debut="2026-09-10", fin="2026-09-15"):
    return {"item_id": item.id, "borrower_id": users[1].id, "date_debut": debut, "date_fin": fin}


@pytest.mark.parametrize(
    "debut,fin,expected",
    [
        ("2026-09-01", "2026-09-05", 201),
        ("2026-09-16", "2026-09-20", 201),
        ("2026-09-08", "2026-09-12", 409),
        ("2026-09-13", "2026-09-18", 409),
        ("2026-09-08", "2026-09-18", 409),
        ("2026-09-11", "2026-09-14", 409),
        ("2026-09-15", "2026-09-18", 201),
        ("2026-09-05", "2026-09-10", 201),
        ("2026-09-10", "2026-09-15", 409),
    ],
)
def test_overlap(client, item, users, debut, fin, expected):
    assert client.post("/reservations", json=payload(item, users)).status_code == 201
    response = client.post("/reservations", json=payload(item, users, debut, fin))
    assert response.status_code == expected


def test_cancellation_and_reuse(client, item, users):
    reservation = client.post("/reservations", json=payload(item, users)).json()
    url = f"/reservations/{reservation['id']}"
    assert client.get(url).status_code == 200
    assert client.patch(url, json={"statut": "annulee"}).status_code == 200
    assert client.patch(url, json={"statut": "annulee"}).status_code == 409
    assert client.post("/reservations", json=payload(item, users)).status_code == 201


def test_validation_and_unavailable(client, db, item, users):
    assert (
        client.post(
            "/reservations", json=payload(item, users, "2026-09-15", "2026-09-10")
        ).status_code
        == 422
    )
    item.disponible = False
    db.flush()
    assert client.post("/reservations", json=payload(item, users)).status_code == 409
    assert db.scalar(select(func.count()).select_from(Reservation)) == 0
    assert (
        client.post("/reservations", json={**payload(item, users), "item_id": 999999}).status_code
        == 404
    )
    assert client.patch("/reservations/999999", json={"statut": "annulee"}).status_code == 404


def test_list_filter_pagination(client, item, users):
    client.post("/reservations", json=payload(item, users))
    response = client.get("/reservations", params={"item_id": item.id, "limit": 1})
    assert len(response.json()) == 1
    assert client.get("/reservations", params={"skip": 1}).json() == []

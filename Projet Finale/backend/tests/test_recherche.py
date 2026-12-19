import pytest

from app.models import Item


def search(client, start, end, **params):
    response = client.get("/items", params={"date_debut": start, "date_fin": end, **params})
    assert response.status_code == 200
    return [item["id"] for item in response.json()]


def test_ac_d_1_disponibles(client, reservation, item, alice, db):
    free = Item(owner_id=alice.id, titre="Vélo pliant", tarif_jour=3, disponible=True)
    blocked = Item(owner_id=alice.id, titre="Vélo cargo", tarif_jour=3, disponible=False)
    unrelated = Item(owner_id=alice.id, titre="Scie", tarif_jour=3, disponible=True)
    db.add_all([free, blocked, unrelated])
    db.flush()
    assert search(client, "2026-09-11", "2026-09-12", q="vélo") == [free.id]
    assert search(client, "2026-09-11", "2026-09-12", q="vélo", limit=1) == [free.id]


def test_ac_d_2_jointif(client, reservation, db):
    assert reservation.item_id in search(client, "2026-09-15", "2026-09-16")
    reservation.statut = "annulee"
    db.flush()
    assert reservation.item_id in search(client, "2026-09-10", "2026-09-15")


@pytest.mark.parametrize(
    "params",
    [
        {"date_debut": "2026-09-10"},
        {"date_fin": "2026-09-10"},
        {"date_debut": "2026-09-10", "date_fin": "2026-09-10"},
        {"date_debut": "2026-09-11", "date_fin": "2026-09-10"},
        {"date_debut": "demain", "date_fin": "2026-09-10"},
    ],
)
def test_ac_d_3_dates(client, params):
    assert client.get("/items", params=params).status_code == 422

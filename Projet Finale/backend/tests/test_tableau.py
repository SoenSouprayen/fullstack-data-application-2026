from datetime import date, timedelta
from decimal import Decimal

import pytest

from app.models import Avis, Item, Reservation
from app.services import tableau

URL = "/tableau-de-bord"
JOUR = date(2026, 9, 15)


@pytest.fixture(autouse=True)
def date_fixe(monkeypatch):
    monkeypatch.setattr(tableau, "aujourd_hui", lambda: JOUR)


def bilan(client):
    response = client.get(URL)
    assert response.status_code == 200
    return response.json()


def test_ac_tb_1_prive(client, client_carol, reservation, alice):
    assert client.get(URL).status_code == 401
    result = client_carol.get(URL, params={"user_id": alice.id}).json()
    assert result == {
        "nom": "Carol",
        "jour": "2026-09-15",
        "annonces": 0,
        "prets_termines": 0,
        "prets_en_cours": 0,
        "emprunts_en_cours": 0,
        "retards": 0,
        "revenus_estimes": "0.00",
        "note_moyenne": None,
        "nombre_avis": 0,
        "retours": [],
    }


def test_ac_tb_2_notes(db, alice, bob, item, client_alice, client_bob):
    second = Item(owner_id=alice.id, titre="Perceuse", tarif_jour=7, disponible=False)
    db.add(second)
    db.flush()
    for i, (objet, note) in enumerate([(item, 5), (item, 5), (second, 2), (second, None)]):
        loan = Reservation(
            item_id=objet.id, tarif_jour=objet.tarif_jour, borrower_id=bob.id,
            date_debut=JOUR - timedelta(days=i+1), date_fin=JOUR - timedelta(days=i),
            statut="terminee",
        )
        db.add(loan)
        db.flush()
        if note:
            db.add(Avis(reservation_id=loan.id, note=note))
    db.flush()
    owner = bilan(client_alice)
    assert owner["annonces"] == 2
    assert owner["prets_termines"] == 4
    assert owner["nombre_avis"] == 3 and owner["note_moyenne"] == 4
    assert Decimal(owner["revenus_estimes"]) == Decimal("31.00")
    assert owner["retards"] == 0 and owner["retours"] == []
    borrower = bilan(client_bob)
    assert borrower["nombre_avis"] == borrower["prets_termines"] == 0
    assert borrower["revenus_estimes"] == "0.00"


def test_ac_tb_3_tarif(client_alice, client_bob, item):
    data = {
        "item_id": item.id, "date_debut": "2026-09-10", "date_fin": "2026-09-15",
        "tarif_jour": 1,
    }
    loan = client_bob.post("/reservations", json=data).json()
    assert bilan(client_alice)["revenus_estimes"] == "0.00"
    assert client_alice.patch(f"/items/{item.id}", json={"tarif_jour": 20}).status_code == 200
    assert client_alice.post(f"/reservations/{loan['id']}/cloture").status_code == 200
    assert bilan(client_alice)["revenus_estimes"] == "42.50"
    assert bilan(client_bob)["revenus_estimes"] == "0.00"


def test_ac_tb_4_dates(db, client_alice, client_bob, reservation):
    owner = bilan(client_alice)
    borrower = bilan(client_bob)
    assert owner["prets_en_cours"] == borrower["emprunts_en_cours"] == 1
    assert owner["emprunts_en_cours"] == borrower["prets_en_cours"] == 0
    assert owner["retards"] == borrower["retards"] == 0
    assert owner["retours"][0]["a_rendre"] is False
    assert borrower["retours"][0]["a_rendre"] is True

    reservation.date_fin = JOUR - timedelta(days=1)
    db.flush()
    assert bilan(client_bob)["retards"] == bilan(client_alice)["retards"] == 1
    reservation.statut = "annulee"
    db.flush()
    assert bilan(client_alice)["retards"] == 0
    assert bilan(client_alice)["revenus_estimes"] == "0.00"
    assert bilan(client_bob)["retours"] == []

    reservation.statut = "active"
    reservation.date_debut = JOUR + timedelta(days=1)
    reservation.date_fin = JOUR + timedelta(days=2)
    db.flush()
    assert bilan(client_bob)["emprunts_en_cours"] == 0
    assert bilan(client_alice)["retours"] == []
    reservation.date_debut = JOUR
    db.flush()
    assert bilan(client_bob)["emprunts_en_cours"] == 1


def test_ac_tb_5_echeances(db, alice, bob, client_bob):
    for i in [3, 0, 4, 1, -1, 2]:
        item = Item(owner_id=alice.id, titre=f"Outil {i}", tarif_jour=5)
        db.add(item)
        db.flush()
        db.add(Reservation(
            item_id=item.id, borrower_id=bob.id, tarif_jour=5,
            date_debut=JOUR - timedelta(days=3), date_fin=JOUR + timedelta(days=i),
        ))
    db.flush()
    result = bilan(client_bob)
    assert result["emprunts_en_cours"] == 6 and result["retards"] == 1
    assert [r["titre"] for r in result["retours"]] == [
        "Outil -1", "Outil 0", "Outil 1", "Outil 2", "Outil 3"
    ]

import pytest
from sqlalchemy.exc import IntegrityError

from app.models import Avis, Item, Reservation


def close(client, reservation):
    return client.post(f"/reservations/{reservation.id}/cloture")


def review(client, reservation, note=4, **payload):
    return client.post(f"/reservations/{reservation.id}/avis", json={"note": note, **payload})


def test_ac_c_1_cloture(client_alice, reservation):
    response = close(client_alice, reservation)
    assert response.status_code == 200
    assert response.json()["statut"] == "terminee"


def test_ac_c_2_propriete(client_bob, reservation):
    assert close(client_bob, reservation).status_code == 403
    assert reservation.statut == "active"


@pytest.mark.parametrize("statut", ["annulee", "terminee"])
def test_ac_c_3_statut(client_alice, reservation, db, statut):
    reservation.statut = statut
    db.flush()
    assert close(client_alice, reservation).status_code == 409


def test_ac_c_4_connexion(client, reservation):
    assert close(client, reservation).status_code == 401


@pytest.mark.parametrize("commentaire", [None, "Matériel en bon état"])
def test_ac_a_1_creation(client_alice, client_bob, reservation, commentaire):
    assert close(client_alice, reservation).status_code == 200
    response = review(client_bob, reservation, commentaire=commentaire)
    assert response.status_code == 201
    assert response.json()["id"] > 0
    assert response.json() == {
        "id": response.json()["id"],
        "reservation_id": reservation.id,
        "note": 4,
        "commentaire": commentaire,
    }


def test_ac_a_2_connexion(client, client_alice, reservation):
    assert close(client_alice, reservation).status_code == 200
    assert review(client, reservation).status_code == 401


def test_ac_a_3_emprunteur(client_alice, client_carol, reservation):
    assert close(client_alice, reservation).status_code == 200
    assert review(client_alice, reservation).status_code == 403
    assert review(client_carol, reservation).status_code == 403


@pytest.mark.parametrize("statut", ["active", "annulee"])
def test_ac_a_4_statut(client_bob, reservation, db, statut):
    reservation.statut = statut
    db.flush()
    assert review(client_bob, reservation).status_code == 409


def test_ac_a_5_unique(client_alice, client_bob, reservation):
    assert close(client_alice, reservation).status_code == 200
    assert review(client_bob, reservation).status_code == 201
    response = review(client_bob, reservation, note=1)
    assert response.status_code == 409
    assert "déjà" in response.json()["detail"]


@pytest.mark.parametrize("note", [0, 6, 2.5, True, "4"])
def test_ac_a_6_note(client_alice, client_bob, reservation, note):
    assert close(client_alice, reservation).status_code == 200
    assert review(client_bob, reservation, note=note).status_code == 422


def test_ac_a_7_inconnue(client_bob):
    assert client_bob.post("/reservations/999999/avis", json={"note": 5}).status_code == 404


def test_ac_r_1_moyenne(client, client_bob, reservation, item, db, alice):
    same_item = Reservation(
        item_id=item.id,
        tarif_jour=item.tarif_jour,
        borrower_id=reservation.borrower_id,
        date_debut=reservation.date_debut,
        date_fin=reservation.date_fin,
        statut="terminee",
    )
    other_item = Item(owner_id=alice.id, titre="Scie", tarif_jour=3)
    db.add_all([same_item, other_item])
    db.flush()
    other_reservation = Reservation(
        item_id=other_item.id,
        tarif_jour=other_item.tarif_jour,
        borrower_id=reservation.borrower_id,
        date_debut=reservation.date_debut,
        date_fin=reservation.date_fin,
        statut="terminee",
    )
    reservation.statut = "terminee"
    db.add(other_reservation)
    db.flush()
    for loan, note in [(reservation, 2), (same_item, 5), (other_reservation, 1)]:
        assert review(client_bob, loan, note).status_code == 201
    assert client.get(f"/items/{item.id}").json()["reputation"] == {"moyenne": 3.5, "nombre": 2}


def test_ac_r_2_vide(client, item):
    response = client.get(f"/items/{item.id}")
    assert response.status_code == 200
    assert response.json()["reputation"] == {"moyenne": None, "nombre": 0}


@pytest.mark.parametrize("note, contrainte", [(6, "avis_note_check"), (4, "avis_reservation_key")])
def test_contraintes_avis(db, reservation, note, contrainte):
    if contrainte == "avis_reservation_key":
        db.add(Avis(reservation_id=reservation.id, note=3))
        db.flush()
    with pytest.raises(IntegrityError) as error, db.begin_nested():
        db.add(Avis(reservation_id=reservation.id, note=note))
        db.flush()
    assert error.value.orig.diag.constraint_name == contrainte

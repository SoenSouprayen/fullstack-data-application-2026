from unittest.mock import Mock

import pytest

from app.api_client import ApiError, api_client

LOAN = {
    "id": 3,
    "item_id": 1,
    "item": {"titre": "Perceuse"},
    "borrower_id": 4,
    "statut": "terminee",
    "date_debut": "2026-09-10",
    "date_fin": "2026-09-15",
}


@pytest.fixture
def borrower(client, monkeypatch, detail):
    client.cookies.set("access_token", "bob")
    detail["reputation"] = {"moyenne": 4.5, "nombre": 2}
    monkeypatch.setattr(api_client, "me", Mock(return_value={"id": 4}))
    monkeypatch.setattr(api_client, "list_reservations", Mock(return_value=[LOAN]))
    return client


@pytest.fixture
def owner(client, monkeypatch, detail):
    client.cookies.set("access_token", "alice")
    user = {"id": 2, "email": "alice@esiee.fr", "display_name": "Alice"}
    monkeypatch.setattr(api_client, "me", Mock(return_value=user))
    return client


def test_avis_affichage_et_conflit(borrower, monkeypatch):
    send = Mock(side_effect=ApiError(409, "Un avis existe déjà."))
    monkeypatch.setattr(api_client, "create_avis", send)
    page = borrower.get("/items/1")
    assert "4.50/5 (2 avis)" in page.text
    assert "Déposer l’avis" in page.text
    assert "Modifier l’annonce" not in page.text
    response = borrower.post(
        "/items/1/reservations/3/avis", data={"note": "5", "commentaire": "Merci"}
    )
    assert response.status_code == 409
    assert "Un avis existe déjà." in response.text and "Merci" in response.text
    send.assert_called_once_with(3, 5, "Merci", token="bob")


def test_proprietaire_cloture(owner, monkeypatch):
    loan = {**LOAN, "statut": "active"}
    monkeypatch.setattr(api_client, "list_reservations", Mock(return_value=[loan]))
    send = Mock()
    monkeypatch.setattr(api_client, "close_reservation", send)
    page = owner.get("/items/1")
    assert "Clôturer le prêt" in page.text
    assert "Réserver" not in page.text
    response = owner.post("/items/1/reservations/3/cloture", follow_redirects=False)
    assert response.status_code == 303
    assert response.headers["location"] == "/items/1?message=terminee"
    send.assert_called_once_with(3, token="alice")


def test_recherche_relaie_les_filtres(borrower, monkeypatch, item):
    search = Mock(return_value=[item])
    monkeypatch.setattr(api_client, "list_items", search)
    query = "date_debut=2026-09-10&date_fin=2026-09-15"
    response = borrower.get(f"/items?q=Vélo&{query}")
    assert response.status_code == 200
    assert "/items/1?date_debut=2026-09-10&amp;date_fin=2026-09-15" in response.text
    search.assert_called_once_with(
        limit=21, skip=0, q="Vélo", date_debut="2026-09-10", date_fin="2026-09-15"
    )
    assert 'value="2026-09-10"' in borrower.get(f"/items/1?{query}").text


def test_recherche_erreur(client, monkeypatch):
    monkeypatch.setattr(
        api_client, "list_items", Mock(side_effect=ApiError(422, "Indiquez les deux dates."))
    )
    response = client.get("/items?q=Perceuse&date_debut=2026-09-10")
    assert response.status_code == 422
    assert "Indiquez les deux dates." in response.text and "Perceuse" in response.text


def test_historique(borrower):
    response = borrower.get("/historique")
    assert response.status_code == 200
    assert "Perceuse" in response.text
    assert "Emprunt" in response.text and 'href="/items/1"' in response.text


def test_compte(owner, monkeypatch):
    assert "alice@esiee.fr" in owner.get("/compte").text
    update = Mock()
    monkeypatch.setattr(api_client, "update_profile", update)
    response = owner.post("/compte", data={"display_name": "Alice M."}, follow_redirects=False)
    assert response.status_code == 303
    assert response.headers["location"] == "/compte?modifie=ok"
    update.assert_called_once_with("Alice M.", token="alice")


def test_modifier_annonce(owner, monkeypatch):
    update = Mock()
    monkeypatch.setattr(api_client, "update_item", update)
    assert "Modifier l’annonce" in owner.get("/items/1").text
    assert "Supprimer cette annonce" in owner.get("/items/1/modifier").text
    response = owner.post(
        "/items/1/modifier", data={"titre": "Perceuse", "tarif_jour": "5"}, follow_redirects=False
    )
    assert response.status_code == 303
    assert response.headers["location"] == "/items/1?message=modifie"
    update.assert_called_once_with(
        1,
        {"titre": "Perceuse", "tarif_jour": "5", "description": None, "disponible": False},
        token="alice",
    )


def test_refus_modification(borrower):
    assert borrower.get("/items/1/modifier").status_code == 403


def test_suppression_protege_historique(owner, monkeypatch):
    delete = Mock(side_effect=ApiError(409, "Cette annonce a des réservations."))
    monkeypatch.setattr(api_client, "delete_item", delete)
    response = owner.post("/items/1/supprimer")
    assert response.status_code == 409
    assert "Cette annonce a des réservations." in response.text
    delete.assert_called_once_with(1, token="alice")

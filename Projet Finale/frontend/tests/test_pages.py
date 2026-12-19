from unittest.mock import Mock

from app.api_client import ApiError, api_client


def test_accueil(client):
    response = client.get("/", follow_redirects=False)
    assert response.status_code == 303
    assert response.headers["location"] == "/items"
    assert client.get("/static/style.css").status_code == 200
    assert client.get("/items/new").status_code == 200


def test_echappement_html(client, monkeypatch, item):
    monkeypatch.setattr(api_client, "list_items", Mock(return_value=[item]))
    html = client.get("/items").text
    assert "&lt;b&gt;Test XSS&lt;/b&gt;" in html
    assert "<b>Test XSS</b>" not in html


def test_erreurs_api(client, monkeypatch):
    monkeypatch.setattr(api_client, "get_item", Mock(side_effect=ApiError(404, "Item introuvable")))
    assert client.get("/items/999").status_code == 404
    monkeypatch.setattr(
        api_client, "list_items", Mock(side_effect=ApiError(503, "Service indisponible"))
    )
    response = client.get("/items")
    assert response.status_code == 503
    assert "Service indisponible" in response.text


def test_creation_case_decochee(client, monkeypatch, item):
    create = Mock(return_value=item)
    monkeypatch.setattr(api_client, "create_item", create)
    response = client.post(
        "/items", data={"titre": "Perceuse", "tarif_jour": "5"}, follow_redirects=False
    )
    assert response.status_code == 303
    assert response.headers["location"] == "/items/1"
    assert create.call_args.args[0]["disponible"] is False
    assert create.call_args.args[0]["description"] is None


def test_erreur_conserve_la_saisie(client, monkeypatch):
    error = ApiError(422, [{"loc": ["body", "tarif_jour"], "msg": "Doit être positif"}])
    monkeypatch.setattr(api_client, "create_item", Mock(side_effect=error))
    data = {"titre": "Perceuse", "tarif_jour": "0", "description": "Avec mèches"}
    response = client.post("/items", data=data)
    assert response.status_code == 422
    assert "tarif_jour : Doit être positif" in response.text
    assert "Avec mèches" in response.text


def test_conflit_conserve_les_dates(client, monkeypatch, detail):
    client.cookies.set("access_token", "bob")
    monkeypatch.setattr(api_client, "me", Mock(return_value={"id": 3}))
    error = ApiError(409, "Créneau déjà réservé")
    monkeypatch.setattr(api_client, "create_reservation", Mock(side_effect=error))
    dates = {"date_debut": "2026-09-10", "date_fin": "2026-09-15"}
    response = client.post("/items/1/reservations", data=dates)
    assert response.status_code == 409
    assert "Créneau déjà réservé" in response.text
    assert "2026-09-10" in response.text


def test_double_annulation(client, monkeypatch, detail):
    error = ApiError(409, "Cette réservation est déjà annulée.")
    monkeypatch.setattr(api_client, "cancel_reservation", Mock(side_effect=error))
    response = client.post("/reservations/1", data={"item_id": "1", "statut": "annulee"})
    assert response.status_code == 409
    assert "Cette réservation est déjà annulée." in response.text

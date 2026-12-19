from unittest.mock import Mock

from app.api_client import ApiError, api_client


def test_categorie_filtre_et_pagination(client, item, monkeypatch):
    search = Mock(return_value=[item] * 21)
    monkeypatch.setattr(api_client, "list_items", search)
    query = {
        "q": "perceuse", "categorie": "Outillage",
        "date_debut": "2026-09-10", "date_fin": "2026-09-15",
    }
    page = client.get("/items", params=query)
    search.assert_called_once_with(skip=0, limit=21, **query)
    assert '<option value="Outillage" selected>' in page.text
    assert '<small class="category">Outillage</small>' in page.text
    assert 'categorie=Outillage&amp;date_debut=2026-09-10&amp;date_fin=2026-09-15&amp;page=2' in page.text
    assert 'href="/items">Effacer' in page.text


def test_categorie_publication_et_erreur(client, monkeypatch):
    assert '<option value="Autres" selected>' in client.get("/items/new").text
    create = Mock(side_effect=ApiError(422, "Tarif invalide"))
    monkeypatch.setattr(api_client, "create_item", create)
    data = {"titre": "Micro", "categorie": "Audiovisuel", "tarif_jour": "0"}
    page = client.post("/items", data=data)
    assert page.status_code == 422
    assert '<option value="Audiovisuel" selected>' in page.text
    assert create.call_args.args[0]["categorie"] == "Audiovisuel"


def test_categorie_modifier_et_ouvrir(client, monkeypatch, detail):
    client.cookies.set("access_token", "alice")
    monkeypatch.setattr(api_client, "me", Mock(return_value={"id": detail["owner_id"]}))
    update = Mock()
    monkeypatch.setattr(api_client, "update_item", update)
    assert '<option value="Outillage" selected>' in client.get("/items/1/modifier").text
    page = client.post(
        "/items/1/modifier",
        data={"titre": "Capteur", "categorie": "Matériel de laboratoire", "tarif_jour": "5"},
        follow_redirects=False,
    )
    assert page.status_code == 303
    assert update.call_args.args[1]["categorie"] == "Matériel de laboratoire"
    detail["categorie"] = "Matériel de laboratoire"
    assert 'href="/items?categorie=Mat%C3%A9riel%20de%20laboratoire"' in client.get("/items/1").text

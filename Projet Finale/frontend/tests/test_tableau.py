from unittest.mock import Mock

from app.api_client import ApiError, api_client

URL = "/tableau-de-bord"
VIDE = {
    "nom": "Alice",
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


def test_tableau_connexion(client, monkeypatch):
    assert URL not in client.get("/connexion").text
    monkeypatch.setattr(api_client, "tableau", Mock(side_effect=ApiError(401, "Session expirée")))
    page = client.get(URL, follow_redirects=False)
    assert page.status_code == 303
    assert page.headers["location"] == "/connexion?suivant=%2Ftableau-de-bord"
    login = Mock(return_value={"access_token": "alice", "expires_in": 3600})
    monkeypatch.setattr(api_client, "login", login)
    response = client.post("/connexion", data={"suivant": URL}, follow_redirects=False)
    assert response.headers["location"] == URL


def test_tableau_vide(client, monkeypatch):
    client.cookies.set("access_token", "alice")
    stats = Mock(return_value=VIDE.copy())
    monkeypatch.setattr(api_client, "tableau", stats)
    page = client.get(URL)
    stats.assert_called_once_with(token="alice")
    assert page.status_code == 200
    assert 'href="/tableau-de-bord"' in page.text
    assert "Aucun objet à rendre" in page.text and "Aucun avis reçu" in page.text
    assert "0,00 €" in page.text


def test_tableau_retours(client, monkeypatch):
    client.cookies.set("access_token", "alice")
    data = {
        **VIDE, "annonces": 2, "prets_en_cours": 1, "emprunts_en_cours": 1, "retards": 1,
        "revenus_estimes": "42.50", "note_moyenne": 4.5, "nombre_avis": 2,
        "retours": [
            {"titre": "<Vélo>", "date_fin": "2026-09-13", "item_id": 1, "a_rendre": True},
            {"titre": "Scie", "date_fin": "2026-09-15", "item_id": 2, "a_rendre": False},
        ],
    }
    monkeypatch.setattr(api_client, "tableau", Mock(return_value=data))
    html = client.get(URL).text
    assert "42,50 €" in html and "4,50 / 5" in html and "(2 avis)" in html
    assert 'href="/items/1">&lt;Vélo&gt;' in html and 'href="/items/2">Scie' in html
    assert "À rendre" in html and "À récupérer" in html
    assert "13/09/2026" in html and "En retard" in html and "Aujourd’hui" in html

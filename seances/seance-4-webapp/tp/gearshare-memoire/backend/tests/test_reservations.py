import pytest

DATES = {"date_debut": "2026-10-10", "date_fin": "2026-10-15"}


def test_creation_independante_des_items(client):
    response = client.post("/reservations", json={"item_id": 42, **DATES})
    assert response.status_code == 201
    assert response.json() == {"id": 1, "item_id": 42, "statut": "active", **DATES}
    assert client.get("/reservations/1").json() == response.json()


@pytest.mark.parametrize(
    "modification",
    [
        {"date_fin": "2026-10-09"},
        {"date_fin": "2026-10-10"},
        {"date_debut": "hier"},
        {"item_id": 0},
        {"statut": "annulee"},
    ],
)
def test_reservation_invalide(client, modification):
    data = {"item_id": 1, **DATES, **modification}
    assert client.post("/reservations", json=data).status_code == 422
    assert client.get("/reservations").json() == []


def test_filtre_puis_limite(client, reservation_active):
    for item_id in [2, 1, 2]:
        assert client.post("/reservations", json={"item_id": item_id, **DATES}).status_code == 201
    response = client.get("/reservations?item_id=2&limit=1")
    assert response.status_code == 200
    assert response.json() == [{"id": 2, "item_id": 2, "statut": "active", **DATES}]


@pytest.mark.parametrize("query", ["item_id=0", "limit=0", "limit=101"])
def test_parametres_invalides(client, query):
    assert client.get(f"/reservations?{query}").status_code == 422


def test_annulation_et_conflit(client, reservation_active):
    url = f"/reservations/{reservation_active['id']}"
    response = client.post(f"{url}/annuler")
    assert response.status_code == 200
    assert response.json() == {**reservation_active, "statut": "annulee"}
    assert client.post(f"{url}/annuler").status_code == 409
    assert client.get(url).json() == response.json()


def test_reservation_absente(client):
    assert client.get("/reservations/999").status_code == 404
    assert client.post("/reservations/999/annuler").status_code == 404


def test_annulation_depuis_le_frontend(client, reservation_active):
    url = f"/reservations/{reservation_active['id']}"
    assert client.patch(url, json={"statut": "terminee"}).status_code == 422
    response = client.patch(url, json={"statut": "annulee"})
    assert response.status_code == 200
    assert response.json()["statut"] == "annulee"
    assert client.patch(url, json={"statut": "annulee"}).status_code == 409
    assert client.get("/reservations?skip=1").json() == []

import pytest


def test_creation_et_lecture(client):
    data = {"titre": "Perceuse", "tarif_jour": 5}
    response = client.post("/items", json=data)
    assert response.status_code == 201
    item = response.json()
    assert item == {**data, "id": 1, "disponible": True, "description": None}
    assert client.get("/items/1").json() == item


@pytest.mark.parametrize(
    "champ,valeur",
    [
        ("titre", "ab"),
        ("titre", "a" * 121),
        ("description", "x" * 1001),
        ("tarif_jour", 0),
        ("tarif_jour", -1),
        ("id", 12),
    ],
)
def test_creation_invalide(client, champ, valeur):
    data = {"titre": "Vélo", "tarif_jour": 10, champ: valeur}
    response = client.post("/items", json=data)
    assert response.status_code == 422
    assert response.json()["detail"][0]["loc"][-1] == champ
    assert client.get("/items").json() == []


@pytest.mark.parametrize("query", ["skip=-1", "limit=0", "limit=101", "disponible=peut-etre"])
def test_parametres_invalides(client, query):
    assert client.get(f"/items?{query}").status_code == 422


def test_filtres_avant_pagination(client, item_velo):
    for titre in ["Perceuse", "Vélo cargo", "Vélo pliant", "Vélo électrique"]:
        response = client.post(
            "/items", json={"titre": titre, "tarif_jour": 5, "disponible": False}
        )
        assert response.status_code == 201
    params = {"q": "VÉLO", "disponible": False, "skip": 1, "limit": 1}
    response = client.get("/items", params=params)
    assert response.status_code == 200
    assert [item["titre"] for item in response.json()] == ["Vélo pliant"]


def test_put_remplace_tous_les_champs(client, item_velo):
    data = {"titre": "Tente", "tarif_jour": 6}
    url = f"/items/{item_velo['id']}"
    response = client.put(url, json=data)
    assert response.status_code == 200
    assert response.json() == {
        **data,
        "id": item_velo["id"],
        "description": None,
        "disponible": True,
    }
    assert client.get(url).json() == response.json()


def test_patch_garde_les_champs_absents(client, item_velo):
    url = f"/items/{item_velo['id']}"
    response = client.patch(url, json={"disponible": False, "description": None})
    assert response.status_code == 200
    assert response.json() == {**item_velo, "disponible": False, "description": None}
    assert client.get(url).json() == response.json()


@pytest.mark.parametrize("champ", ["titre", "tarif_jour", "disponible"])
def test_patch_null_ne_corrompt_pas_item(client, item_velo, champ):
    url = f"/items/{item_velo['id']}"
    assert client.patch(url, json={champ: None}).status_code == 422
    assert client.get(url).json() == item_velo


def test_suppression(client, item_velo):
    url = f"/items/{item_velo['id']}"
    response = client.delete(url)
    assert response.status_code == 204
    assert response.content == b""
    assert client.get(url).status_code == 404


@pytest.mark.parametrize("method", ["GET", "PUT", "PATCH", "DELETE"])
def test_item_absent(client, method):
    data = {"titre": "Tente", "tarif_jour": 6}
    response = client.request(method, "/items/999", json=data)
    assert response.status_code == 404


@pytest.mark.parametrize("item_id", ["abc", "-1", "0"])
def test_identifiant_invalide(client, item_id):
    assert client.get(f"/items/{item_id}").status_code == 422

import pytest


def test_ac_p_1_nom(client_alice, client_bob, item, alice):
    response = client_alice.patch("/auth/me", json={"display_name": "  Alice M. "})
    assert response.status_code == 200
    assert response.json() == {"id": alice.id, "email": alice.email, "display_name": "Alice M."}
    assert client_alice.get("/auth/me").json() == response.json()
    assert client_bob.get("/auth/me").json()["display_name"] == "Bob"
    owner = client_bob.get(f"/items/{item.id}").json()["owner"]
    assert owner == {"id": alice.id, "display_name": "Alice M."}


def test_ac_p_2_connexion(client):
    assert client.patch("/auth/me", json={"display_name": "Alice"}).status_code == 401


@pytest.mark.parametrize(
    "data",
    [
        {"display_name": "  "},
        {"display_name": "a" * 81},
        {"display_name": "Alice", "id": 12},
        {"display_name": "Alice", "email": "bob@esiee.fr"},
    ],
)
def test_ac_p_3_validation(client_alice, data):
    before = client_alice.get("/auth/me").json()
    assert client_alice.patch("/auth/me", json=data).status_code == 422
    assert client_alice.get("/auth/me").json() == before


def test_ac_p_4_disponibilite(client_alice, client_bob, item):
    url = f"/items/{item.id}"
    assert client_bob.patch(url, json={"disponible": False}).status_code == 403
    assert client_alice.patch(url, json={"disponible": False}).status_code == 200
    assert client_bob.get(url).json()["disponible"] is False


def test_ac_p_5_historique(client_alice, client_bob, reservation):
    response = client_alice.post("/items", json={"titre": "Tente", "tarif_jour": 10})
    assert response.status_code == 201
    assert client_alice.delete(f"/items/{response.json()['id']}").status_code == 204
    assert client_alice.post(f"/reservations/{reservation.id}/cloture").status_code == 200
    assert (
        client_bob.post(f"/reservations/{reservation.id}/avis", json={"note": 5}).status_code == 201
    )
    url = f"/items/{reservation.item_id}"
    assert client_alice.delete(url).status_code == 409
    assert client_bob.get(url).json()["reputation"]["nombre"] == 1
    assert client_bob.get(f"/reservations/{reservation.id}").status_code == 200

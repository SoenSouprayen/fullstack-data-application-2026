import pytest

from app.core.exceptions import AccesRefuse
from app.repositories.item import ItemRepository
from app.schemas.item import ItemCreate
from app.services.item import ItemService

DATA = {"titre": "Perceuse", "tarif_jour": "5.00"}


def actor_client(name, client, client_alice, client_bob):
    return {"anonyme": client, "proprietaire": client_alice, "autre": client_bob}[name]


@pytest.mark.parametrize("actor", ["anonyme", "proprietaire", "autre"])
@pytest.mark.parametrize(
    "method,path,expected",
    [
        ("GET", "/items", (200, 200, 200)),
        ("GET", "/items/{id}", (200, 200, 200)),
        ("POST", "/items", (401, 201, 201)),
        ("PUT", "/items/{id}", (401, 200, 403)),
        ("PATCH", "/items/{id}", (401, 200, 403)),
        ("DELETE", "/items/{id}", (401, 204, 403)),
    ],
)
def test_items_matrix(client, client_alice, client_bob, item, actor, method, path, expected):
    c = actor_client(actor, client, client_alice, client_bob)
    kwargs = {"json": DATA} if method in ("POST", "PUT", "PATCH") else {}
    response = c.request(method, path.format(id=item.id), **kwargs)
    assert response.status_code == expected[["anonyme", "proprietaire", "autre"].index(actor)]
    if response.status_code == 401:
        assert response.headers["www-authenticate"] == "Bearer"


def test_identity_is_from_token(client_alice, alice, bob):
    response = client_alice.post("/items", json={**DATA, "owner_id": bob.id})
    assert response.status_code == 201
    assert response.json()["owner_id"] == alice.id
    assert "owner_id" not in ItemCreate.model_fields


def test_service_enforces_owner_without_http(db, item, bob):
    service = ItemService(ItemRepository(db))
    with pytest.raises(AccesRefuse):
        service.delete(item.id, current_user_id=bob.id)
    assert service.get(item.id).owner_id != bob.id


def test_validation_and_partial_update(client_alice, item):
    assert client_alice.post("/items", json={**DATA, "tarif_jour": 0}).status_code == 422
    assert client_alice.patch(f"/items/{item.id}", json={"titre": None}).status_code == 422
    response = client_alice.patch(
        f"/items/{item.id}", json={"description": None, "disponible": False}
    )
    assert response.status_code == 200 and response.json()["titre"] == "Vélo de ville"
    assert (
        client_alice.get("/items", params={"q": "VÉLO", "disponible": False}).json()[0]["id"]
        == item.id
    )
    assert client_alice.get("/items/999999").status_code == 404


def test_put_remplace_et_patch_conserve(client_alice, item):
    url = f"/items/{item.id}"
    data = {"description": "Avec panier", "disponible": False}
    assert client_alice.patch(url, json=data).status_code == 200
    updated = client_alice.patch(url, json={"tarif_jour": 12}).json()
    assert updated["description"] == "Avec panier"
    assert updated["disponible"] is False
    response = client_alice.put(url, json=DATA)
    assert response.status_code == 200
    assert response.json()["description"] is None
    assert response.json()["disponible"] is True
    assert client_alice.get(url).json()["titre"] == DATA["titre"]

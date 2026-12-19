from sqlalchemy import func, select

from app.models import Item


def test_crud(client, users):
    data = {"owner_id": users[0].id, "titre": "Perceuse", "tarif_jour": "5.00"}
    response = client.post("/items", json=data)
    assert response.status_code == 201
    result = response.json()
    assert result["owner"] == {"id": users[0].id, "display_name": "Alice"}
    assert result["tarif_jour"] == "5.00"
    url = f"/items/{result['id']}"
    assert client.get(url).status_code == 200
    updated = client.patch(url, json={"disponible": False, "description": "Avec mèches"})
    assert updated.status_code == 200
    assert updated.json()["titre"] == "Perceuse"
    assert (
        client.get("/items", params={"q": "PER", "disponible": False}).json()[0]["id"]
        == result["id"]
    )
    assert client.get("/items", params={"disponible": True}).json() == []
    assert client.get("/items", params={"skip": 1}).json() == []
    replaced = client.put(url, json={**data, "owner_id": users[1].id})
    assert replaced.status_code == 200
    assert replaced.json()["owner"]["display_name"] == "Bob"
    assert replaced.json()["description"] is None
    assert replaced.json()["disponible"] is True
    assert client.delete(url).status_code == 204
    assert client.get(url).status_code == 404


def test_invalid_data_never_written(client, db, users):
    data = {"owner_id": users[0].id, "titre": "Vélo", "tarif_jour": "8.50"}
    assert client.post("/items", json={**data, "owner_id": 999999}).status_code == 404
    assert client.post("/items", json={**data, "tarif_jour": 0}).status_code == 422
    assert client.post("/items", json={**data, "tarif_jour": "0.001"}).status_code == 422
    assert db.scalar(select(func.count()).select_from(Item)) == 0


def test_null_patch_and_description(client, item):
    url = f"/items/{item.id}"
    assert client.patch(url, json={"titre": None}).status_code == 422
    assert client.patch(url, json={"description": None}).status_code == 200


def test_health(client):
    assert client.get("/health").json() == {"status": "ok"}


def test_real_dependency_rolls_back_after_flush(client, db, users, monkeypatch):
    from sqlalchemy.orm import Session

    from app.api import deps
    from app.core.exceptions import ConflitMetier
    from app.main import app
    from app.repositories.item import ItemRepository

    # Une vraie dépendance get_db, dans la transaction de test isolée.
    connection = db.connection()
    monkeypatch.setattr(
        deps,
        "SessionLocal",
        lambda: Session(bind=connection, join_transaction_mode="create_savepoint"),
    )
    original_add = ItemRepository.add

    def add_then_fail(repository, item):
        original_add(repository, item)
        raise ConflitMetier("Erreur après flush")

    monkeypatch.setattr(ItemRepository, "add", add_then_fail)
    app.dependency_overrides.pop(deps.get_db)
    try:
        response = client.post(
            "/items", json={"owner_id": users[0].id, "titre": "Objet annulé", "tarif_jour": "5.00"}
        )
        assert response.status_code == 409
        assert db.scalar(select(func.count()).select_from(Item)) == 0
    finally:
        app.dependency_overrides[deps.get_db] = lambda: db

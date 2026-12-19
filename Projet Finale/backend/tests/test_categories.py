import pytest
from sqlalchemy.exc import IntegrityError

from app.models import Item


def test_ac_cat_1_publication(client, client_alice):
    categories = client.get("/items/categories").json()
    assert categories == [
        "Informatique", "Électronique", "Audiovisuel", "Outillage", "Matériel de laboratoire", "Autres"
    ]
    data = {"titre": "Multimètre", "tarif_jour": 4}
    assert client_alice.post("/items", json=data).json()["categorie"] == "Autres"
    for categorie in categories:
        response = client_alice.post("/items", json={**data, "categorie": categorie})
        assert response.status_code == 201
        detail = client.get(f"/items/{response.json()['id']}").json()
        assert detail["categorie"] == categorie


def test_ac_cat_2_modification(client_alice, client_bob, item):
    url = f"/items/{item.id}"
    data = {"categorie": "Outillage"}
    assert client_bob.patch(url, json=data).status_code == 403
    assert client_alice.patch(url, json=data).json()["categorie"] == "Outillage"
    assert client_alice.patch(url, json={"tarif_jour": 5}).json()["categorie"] == "Outillage"
    replacement = {"titre": "Vélo", "tarif_jour": "5.00"}
    assert client_alice.put(url, json=replacement).json()["categorie"] == "Autres"


def test_ac_cat_3_filtre(client, db, alice, item, reservation):
    item.categorie = "Électronique"
    for titre, categorie in [
        ("Vélo bleu", "Autres"),
        ("Multimètre", "Électronique"),
        ("Vélo rouge", "Électronique"),
        ("Vélo vert", "Électronique"),
    ]:
        db.add(Item(owner_id=alice.id, titre=titre, categorie=categorie, tarif_jour=9))
    db.flush()
    filters = {
        "q": "vélo", "categorie": "Électronique", "limit": 1,
        "date_debut": "2026-09-11", "date_fin": "2026-09-12",
    }
    assert client.get("/items", params=filters).json()[0]["titre"] == "Vélo rouge"
    assert client.get("/items", params={**filters, "skip": 1}).json()[0]["titre"] == "Vélo vert"
    assert len(client.get("/items").json()) == 5


@pytest.mark.parametrize("categorie", ["Inconnue", "", None])
def test_ac_cat_4_validation(client_alice, item, categorie):
    data = {"titre": "Scie", "tarif_jour": 4, "categorie": categorie}
    assert client_alice.post("/items", json=data).status_code == 422
    assert client_alice.patch(f"/items/{item.id}", json={"categorie": categorie}).status_code == 422
    if categorie is not None:
        assert client_alice.get("/items", params={"categorie": categorie}).status_code == 422


def test_contrainte_categorie(db, item):
    with pytest.raises(IntegrityError) as error, db.begin_nested():
        item.categorie = "Inconnue"
        db.flush()
    assert error.value.orig.diag.constraint_name == "items_categorie_check"

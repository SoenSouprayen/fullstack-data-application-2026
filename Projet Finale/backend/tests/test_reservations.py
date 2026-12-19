import pytest

DATES = {"date_debut": "2026-09-10", "date_fin": "2026-09-15"}


@pytest.mark.parametrize(
    "actor,expected", [("anonyme", 401), ("proprietaire", 403), ("emprunteur", 201), ("autre", 201)]
)
def test_create_matrix(client, client_alice, client_bob, client_carol, item, actor, expected):
    c = {
        "anonyme": client,
        "proprietaire": client_alice,
        "emprunteur": client_bob,
        "autre": client_carol,
    }[actor]
    assert c.post("/reservations", json={"item_id": item.id, **DATES}).status_code == expected


@pytest.mark.parametrize("actor", ["anonyme", "proprietaire", "emprunteur", "autre"])
@pytest.mark.parametrize(
    "method,path,expected",
    [
        ("GET", "/reservations", (401, 200, 200, 200)),
        ("GET", "/reservations/{id}", (401, 200, 200, 403)),
        ("PATCH", "/reservations/{id}", (401, 200, 200, 403)),
    ],
)
def test_reservations_matrix(
    client, client_alice, client_bob, client_carol, reservation, actor, method, path, expected
):
    names = ["anonyme", "proprietaire", "emprunteur", "autre"]
    c = dict(zip(names, [client, client_alice, client_bob, client_carol]))[actor]
    response = c.request(
        method,
        path.format(id=reservation.id),
        **({"json": {"statut": "annulee"}} if method == "PATCH" else {}),
    )
    assert response.status_code == expected[names.index(actor)]
    if path == "/reservations" and actor == "autre":
        assert response.json() == []


@pytest.mark.parametrize(
    "debut,fin,expected",
    [
        ("2026-09-01", "2026-09-05", 201),
        ("2026-09-16", "2026-09-20", 201),
        ("2026-09-08", "2026-09-12", 409),
        ("2026-09-13", "2026-09-18", 409),
        ("2026-09-08", "2026-09-18", 409),
        ("2026-09-11", "2026-09-14", 409),
        ("2026-09-15", "2026-09-18", 201),
        ("2026-09-05", "2026-09-10", 201),
        ("2026-09-10", "2026-09-15", 409),
    ],
)
def test_overlap(client_bob, reservation, debut, fin, expected):
    response = client_bob.post(
        "/reservations", json={"item_id": reservation.item_id, "date_debut": debut, "date_fin": fin}
    )
    assert response.status_code == expected


def test_borrower_from_token(client_carol, carol, bob, item):
    response = client_carol.post(
        "/reservations", json={"item_id": item.id, "borrower_id": bob.id, **DATES}
    )
    assert response.status_code == 201 and response.json()["borrower_id"] == carol.id


def test_cancel_twice_and_reuse(client_bob, reservation):
    url = f"/reservations/{reservation.id}"
    assert client_bob.patch(url, json={"statut": "annulee"}).status_code == 200
    assert client_bob.patch(url, json={"statut": "annulee"}).status_code == 409
    assert (
        client_bob.post("/reservations", json={"item_id": reservation.item_id, **DATES}).status_code
        == 201
    )


def test_unavailable_and_dates(client_bob, db, item):
    data = {"item_id": item.id, **DATES}
    assert (
        client_bob.post("/reservations", json={**data, "date_fin": "2026-09-01"}).status_code == 422
    )
    item.disponible = False
    db.flush()
    assert client_bob.post("/reservations", json=data).status_code == 409
    assert client_bob.post("/reservations", json={**data, "item_id": 999999}).status_code == 404


def test_historique_prive(client_alice, client_bob, client_carol, reservation, item):
    params = {"item_id": item.id}
    for client in (client_alice, client_bob):
        history = client.get("/reservations", params=params).json()
        assert len(history) == 1
        assert history[0]["id"] == reservation.id
        assert history[0]["item"] == {"titre": item.titre}
    assert client_carol.get("/reservations", params=params).json() == []


def test_cloture_inconnue(client_alice):
    assert client_alice.post("/reservations/999999/cloture").status_code == 404

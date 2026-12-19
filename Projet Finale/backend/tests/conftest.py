import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, text
from sqlalchemy.engine import make_url
from sqlalchemy.orm import Session

from app.api.deps import get_db
from app.core.config import settings
from app.core.security import create_access_token
from app.main import app
from app.models import Base, Item, Reservation, User


@pytest.fixture(scope="session")
def connection():
    url = settings.test_database_url
    if not url or make_url(url).database == make_url(settings.database_url).database:
        raise RuntimeError("Utiliser une base de test distincte")
    engine = create_engine(url)
    # Le schéma de test disparaît à la fermeture de la transaction.
    with engine.connect() as conn:
        conn.execute(text("CREATE SCHEMA tests_session"))
        conn.execute(text("SET LOCAL search_path TO tests_session"))
        Base.metadata.create_all(conn)
        yield conn
    engine.dispose()


@pytest.fixture
def db(connection):
    transaction = connection.begin_nested()
    with Session(bind=connection, autoflush=False, join_transaction_mode="create_savepoint") as session:
        yield session
    transaction.rollback()


@pytest.fixture
def client(db):
    app.dependency_overrides[get_db] = lambda: db
    with TestClient(app) as client:
        yield client
    app.dependency_overrides.clear()


def make_user(db, name):
    user = User(email=f"{name.lower()}@esiee.fr", display_name=name, password_hash="x")
    db.add(user)
    db.flush()
    return user


@pytest.fixture
def alice(db):
    return make_user(db, "Alice")


@pytest.fixture
def bob(db):
    return make_user(db, "Bob")


@pytest.fixture
def carol(db):
    return make_user(db, "Carol")


@pytest.fixture
def client_alice(client, alice):
    with TestClient(app, headers={"Authorization": f"Bearer {create_access_token(alice.id)}"}) as c:
        yield c


@pytest.fixture
def client_bob(client, bob):
    with TestClient(app, headers={"Authorization": f"Bearer {create_access_token(bob.id)}"}) as c:
        yield c


@pytest.fixture
def client_carol(client, carol):
    with TestClient(app, headers={"Authorization": f"Bearer {create_access_token(carol.id)}"}) as c:
        yield c


@pytest.fixture
def item(db, alice):
    item = Item(owner_id=alice.id, titre="Vélo de ville", tarif_jour=8.50, disponible=True)
    db.add(item)
    db.flush()
    return item


@pytest.fixture
def reservation(db, item, bob):
    from datetime import date

    r = Reservation(
        item_id=item.id,
        tarif_jour=item.tarif_jour,
        borrower_id=bob.id,
        date_debut=date(2026, 9, 10),
        date_fin=date(2026, 9, 15),
        statut="active",
    )
    db.add(r)
    db.flush()
    return r

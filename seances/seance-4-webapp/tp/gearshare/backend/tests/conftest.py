import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.engine import make_url
from sqlalchemy.orm import Session

from app.api.deps import get_db
from app.core.config import settings
from app.main import app
from app.models import Base, Item, User


@pytest.fixture(scope="session")
def engine():
    url = settings.test_database_url
    if not url or make_url(url).database == make_url(settings.database_url).database:
        raise RuntimeError("Configurer une base TEST_DATABASE_URL différente de la base principale")
    engine = create_engine(url)
    Base.metadata.create_all(engine)
    yield engine
    engine.dispose()


@pytest.fixture
def db(engine):
    with engine.connect() as connection:
        transaction = connection.begin()
        session = Session(
            bind=connection, autoflush=False, join_transaction_mode="create_savepoint"
        )
        try:
            yield session
        finally:
            session.close()
            transaction.rollback()


@pytest.fixture
def client(db):
    app.dependency_overrides[get_db] = lambda: db
    with TestClient(app) as client:
        yield client
    app.dependency_overrides.clear()


@pytest.fixture
def users(db):
    users = [
        User(email="alice@test.fr", display_name="Alice", password_hash="secret"),
        User(email="bob@test.fr", display_name="Bob", password_hash="secret"),
    ]
    db.add_all(users)
    db.flush()
    return users


@pytest.fixture
def item(db, users):
    item = Item(owner_id=users[0].id, titre="Vélo de ville", tarif_jour=8.50, disponible=True)
    db.add(item)
    db.flush()
    return item

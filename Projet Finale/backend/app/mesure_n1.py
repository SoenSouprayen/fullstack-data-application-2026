"""Comparer les SELECT sur la base de test, sans conserver les données."""

from sqlalchemy import create_engine, select
from sqlalchemy.engine import make_url
from sqlalchemy.orm import Session, selectinload

from app.core.config import settings
from app.models import Base, Item, User


def main():
    url = settings.test_database_url
    if not url or make_url(url).database == make_url(settings.database_url).database:
        raise RuntimeError("Utiliser une base de test distincte")

    engine = create_engine(url, echo=True)
    Base.metadata.create_all(engine)
    with Session(engine) as db:
        for i in range(20):
            owner = User(
                email=f"mesure{i}@test.fr", display_name=f"Étudiant {i}", password_hash="x"
            )
            db.add(owner)
            db.flush()
            if i == 0:
                first_id = owner.id
            db.add(Item(owner_id=first_id, titre=f"Commun {i}", tarif_jour=5))
            db.add(Item(owner_id=owner.id, titre=f"Distinct {i}", tarif_jour=5))
        db.flush()

        for group in ("Commun", "Distinct"):
            query = select(Item).where(Item.titre.like(f"{group} %"))
            for mode in ("avant", "après"):
                db.expunge_all()
                print(group, mode)
                if mode == "après":
                    query = query.options(selectinload(Item.owner))
                items = list(db.scalars(query))
                names = [item.owner.display_name for item in items]
                print(len(names), "matériels")
        db.rollback()


if __name__ == "__main__":
    main()

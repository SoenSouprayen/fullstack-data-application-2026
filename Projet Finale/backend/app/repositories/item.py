from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload

from app.models import Avis, Item, Reservation
from app.repositories.reservation import overlap_query


class ItemRepository:
    def __init__(self, db: Session):
        self.db = db

    def get(self, item_id: int, *, lock: bool = False):
        query = select(Item).where(Item.id == item_id)
        if lock:
            query = query.with_for_update()
        return self.db.scalar(query)

    def reputation(self, item_id):
        query = (
            select(func.avg(Avis.note), func.count(Avis.id))
            .join(Reservation, Avis.reservation_id == Reservation.id)
            .where(Reservation.item_id == item_id)
        )
        moyenne, nombre = self.db.execute(query).one()
        return {"moyenne": moyenne, "nombre": nombre}

    def list(
        self, skip=0, limit=20, q=None, disponible=None, date_debut=None, date_fin=None, categorie=None
    ):
        query = select(Item).options(selectinload(Item.owner)).order_by(Item.id)
        if q is not None:
            # autoescape traite % et _ comme du texte saisi, pas comme des jokers.
            query = query.where(Item.titre.icontains(q, autoescape=True))
        if categorie is not None:
            query = query.where(Item.categorie == categorie)
        if disponible is not None:
            query = query.where(Item.disponible == disponible)
        if date_debut is not None:
            query = query.where(
                Item.disponible.is_(True), ~overlap_query(Item.id, date_debut, date_fin).exists()
            )
        return list(self.db.scalars(query.offset(skip).limit(limit)))

    def add(self, item: Item):
        self.db.add(item)
        self.db.flush()
        return item

    def save(self, item: Item):
        self.db.flush()
        return item

    def delete(self, item: Item):
        self.db.delete(item)
        self.db.flush()

    def has_reservations(self, item_id):
        query = select(Reservation.id).where(Reservation.item_id == item_id).limit(1)
        return self.db.scalar(query) is not None

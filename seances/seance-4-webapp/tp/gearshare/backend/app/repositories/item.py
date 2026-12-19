from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.models import Item


class ItemRepository:
    def __init__(self, db: Session):
        self.db = db

    def get(self, item_id: int, *, lock: bool = False):
        query = select(Item).where(Item.id == item_id)
        if lock:
            query = query.with_for_update()
        return self.db.scalar(query)

    def list(self, skip=0, limit=20, q=None, disponible=None):
        query = select(Item).options(selectinload(Item.owner)).order_by(Item.id)
        if q is not None:
            # autoescape traite % et _ comme du texte saisi, pas comme des jokers.
            query = query.where(Item.titre.icontains(q, autoescape=True))
        if disponible is not None:
            query = query.where(Item.disponible == disponible)
        return list(self.db.scalars(query.offset(skip).limit(limit)))

    def add(self, item: Item):
        self.db.add(item)
        self.db.flush()
        return item

    def save(self, item: Item):
        self.db.expire(item, ["owner"])
        self.db.flush()
        return item

    def delete(self, item: Item):
        self.db.delete(item)
        self.db.flush()

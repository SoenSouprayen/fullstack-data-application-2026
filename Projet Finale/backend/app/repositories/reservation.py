from sqlalchemy import or_, select
from sqlalchemy.orm import Session, selectinload

from app.models import Item, Reservation


class ReservationRepository:
    def __init__(self, db: Session):
        self.db = db

    def get(self, reservation_id: int, *, lock=False):
        query = select(Reservation).where(Reservation.id == reservation_id)
        if lock:
            query = query.with_for_update()
        return self.db.scalar(query)

    def list(self, *, current_user_id, skip=0, limit=20, item_id=None):
        query = (
            select(Reservation)
            .join(Item)
            .options(selectinload(Reservation.item))
            .where(
                or_(Reservation.borrower_id == current_user_id, Item.owner_id == current_user_id)
            )
            .order_by(Reservation.id)
        )
        if item_id is not None:
            query = query.where(Reservation.item_id == item_id)
        return list(self.db.scalars(query.offset(skip).limit(limit)))

    def has_overlap(self, item_id, debut, fin):
        query = select(overlap_query(item_id, debut, fin).exists())
        return self.db.scalar(query)

    def add(self, reservation: Reservation):
        self.db.add(reservation)
        self.db.flush()
        return reservation

    def save(self, reservation: Reservation):
        self.db.flush()
        return reservation


def overlap_query(item_id, debut, fin):
    # [début, fin[ : deux créneaux jointifs ne se chevauchent pas.
    return select(Reservation.id).where(
        Reservation.item_id == item_id,
        Reservation.statut == "active",
        Reservation.date_debut < fin,
        Reservation.date_fin > debut,
    )

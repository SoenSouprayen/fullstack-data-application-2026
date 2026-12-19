from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Reservation


class ReservationRepository:
    def __init__(self, db: Session):
        self.db = db

    def get(self, reservation_id: int, *, lock=False):
        query = select(Reservation).where(Reservation.id == reservation_id)
        if lock:
            query = query.with_for_update()
        return self.db.scalar(query)

    def list(self, skip=0, limit=20, item_id=None):
        query = select(Reservation).order_by(Reservation.id)
        if item_id is not None:
            query = query.where(Reservation.item_id == item_id)
        return list(self.db.scalars(query.offset(skip).limit(limit)))

    def has_overlap(self, item_id, debut, fin):
        # [début, fin[ : deux créneaux jointifs ne se chevauchent pas.
        query = (
            select(Reservation.id)
            .where(
                Reservation.item_id == item_id,
                Reservation.statut == "active",
                Reservation.date_debut < fin,
                Reservation.date_fin > debut,
            )
            .limit(1)
        )
        return self.db.scalar(query) is not None

    def add(self, reservation: Reservation):
        self.db.add(reservation)
        self.db.flush()
        return reservation

    def save(self, reservation: Reservation):
        self.db.flush()
        return reservation

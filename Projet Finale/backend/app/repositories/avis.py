from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Avis


class AvisRepository:
    def __init__(self, db: Session):
        self.db = db

    def exists(self, reservation_id):
        return (
            self.db.scalar(select(Avis.id).where(Avis.reservation_id == reservation_id)) is not None
        )

    def add(self, avis):
        self.db.add(avis)
        self.db.flush()
        return avis

from sqlalchemy import CheckConstraint, ForeignKey, Identity, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base


class Avis(Base):
    __tablename__ = "avis"
    __table_args__ = (
        UniqueConstraint("reservation_id", name="avis_reservation_key"),
        CheckConstraint("note BETWEEN 1 AND 5", name="avis_note_check"),
    )

    id: Mapped[int] = mapped_column(Identity(always=True), primary_key=True)
    reservation_id: Mapped[int] = mapped_column(
        ForeignKey("reservations.id", name="avis_reservation_fkey", ondelete="CASCADE")
    )
    note: Mapped[int]
    commentaire: Mapped[str | None] = mapped_column(String(1000))

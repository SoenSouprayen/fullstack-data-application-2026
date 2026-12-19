from app.core.exceptions import ConflitMetier, Introuvable
from app.models import Reservation
from app.repositories.item import ItemRepository
from app.repositories.reservation import ReservationRepository
from app.repositories.user import UserRepository


class ReservationService:
    def __init__(
        self, reservations: ReservationRepository, items: ItemRepository, users: UserRepository
    ):
        self.reservations, self.items, self.users = reservations, items, users

    def get(self, reservation_id, *, lock=False):
        reservation = self.reservations.get(reservation_id, lock=lock)
        if reservation is None:
            raise Introuvable(f"Réservation {reservation_id} introuvable")
        return reservation

    def list(self, **filters):
        return self.reservations.list(**filters)

    def create(self, payload):
        # Verrouiller l'item sérialise deux réservations concurrentes du même matériel.
        item = self.items.get(payload.item_id, lock=True)
        if item is None:
            raise Introuvable(f"Item {payload.item_id} introuvable")
        if not item.disponible:
            raise ConflitMetier("Ce matériel est indisponible.")
        if self.users.get(payload.borrower_id) is None:
            raise Introuvable(f"Emprunteur {payload.borrower_id} introuvable")
        if self.reservations.has_overlap(payload.item_id, payload.date_debut, payload.date_fin):
            raise ConflitMetier("Ce matériel est déjà réservé sur ce créneau.")
        return self.reservations.add(Reservation(**payload.model_dump(), statut="active"))

    def cancel(self, reservation_id):
        reservation = self.get(reservation_id, lock=True)
        if reservation.statut != "active":
            raise ConflitMetier("Seule une réservation active peut être annulée.")
        reservation.statut = "annulee"
        return self.reservations.save(reservation)

from app.core.exceptions import AccesRefuse, ConflitMetier, Introuvable
from app.models import Reservation
from app.repositories.item import ItemRepository
from app.repositories.reservation import ReservationRepository


class ReservationService:
    def __init__(self, reservations: ReservationRepository, items: ItemRepository):
        self.reservations = reservations
        self.items = items

    def _get(self, reservation_id, *, lock=False):
        reservation = self.reservations.get(reservation_id, lock=lock)
        if reservation is None:
            raise Introuvable(f"Réservation {reservation_id} introuvable")
        return reservation

    def check_access(self, reservation, current_user_id):
        item = self.items.get(reservation.item_id)
        if item is None:
            raise Introuvable(f"Matériel {reservation.item_id} introuvable")
        if current_user_id not in (reservation.borrower_id, item.owner_id):
            raise AccesRefuse("Cette réservation ne vous concerne pas.")

    def get(self, reservation_id, *, current_user_id):
        reservation = self._get(reservation_id)
        self.check_access(reservation, current_user_id)
        return reservation

    def list(self, *, current_user_id, **filters):
        # Historique privé : uniquement ses emprunts et les prêts de son matériel.
        return self.reservations.list(current_user_id=current_user_id, **filters)

    def create(self, payload, *, current_user_id):
        item = self.items.get(payload.item_id, lock=True)
        if item is None:
            raise Introuvable(f"Item {payload.item_id} introuvable")
        if item.owner_id == current_user_id:
            raise AccesRefuse("Vous ne pouvez pas réserver votre propre matériel.")
        if not item.disponible:
            raise ConflitMetier("Ce matériel est indisponible.")
        if self.reservations.has_overlap(payload.item_id, payload.date_debut, payload.date_fin):
            raise ConflitMetier("Ce matériel est déjà réservé sur ce créneau.")
        return self.reservations.add(
            Reservation(
                **payload.model_dump(),
                borrower_id=current_user_id,
                tarif_jour=item.tarif_jour,
                statut="active",
            )
        )

    def cancel(self, reservation_id, *, current_user_id):
        reservation = self._get(reservation_id, lock=True)
        self.check_access(reservation, current_user_id)
        if reservation.statut != "active":
            raise ConflitMetier("Seule une réservation active peut être annulée.")
        reservation.statut = "annulee"
        return self.reservations.save(reservation)

    def close(self, reservation_id, *, current_user_id):
        reservation = self._get(reservation_id, lock=True)
        item = self.items.get(reservation.item_id)
        if item is None:
            raise Introuvable(f"Réservation {reservation_id} introuvable")
        if item.owner_id != current_user_id:
            raise AccesRefuse("Seul le propriétaire peut clôturer ce prêt.")
        if reservation.statut != "active":
            raise ConflitMetier("Seul un prêt actif peut être clôturé.")
        reservation.statut = "terminee"
        return self.reservations.save(reservation)

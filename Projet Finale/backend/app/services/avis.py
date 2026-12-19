from app.core.exceptions import AccesRefuse, ConflitMetier, Introuvable
from app.models import Avis


class AvisService:
    def __init__(self, avis, reservations):
        self.avis = avis
        self.reservations = reservations

    def create(self, reservation_id, payload, *, current_user_id):
        reservation = self.reservations.get(reservation_id, lock=True)
        if reservation is None:
            raise Introuvable(f"Réservation {reservation_id} introuvable")
        if reservation.borrower_id != current_user_id:
            raise AccesRefuse("Seul l'emprunteur peut déposer un avis.")
        if reservation.statut != "terminee":
            raise ConflitMetier("Le prêt doit être terminé pour déposer un avis.")
        if self.avis.exists(reservation_id):
            raise ConflitMetier("Un avis existe déjà pour ce prêt.")
        return self.avis.add(Avis(reservation_id=reservation_id, **payload.model_dump()))

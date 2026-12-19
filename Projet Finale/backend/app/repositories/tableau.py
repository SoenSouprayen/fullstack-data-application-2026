from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from app.models import Avis, Item, Reservation


class TableauRepository:
    def __init__(self, db: Session):
        self.db = db

    def annonces(self, user_id):
        return self.db.scalar(select(func.count(Item.id)).where(Item.owner_id == user_id))

    def bilan_prets(self, user_id):
        duree = Reservation.date_fin - Reservation.date_debut
        query = (
            select(
                func.count(Reservation.id).label("prets_termines"),
                func.sum(duree * Reservation.tarif_jour).label("revenus"),
                func.avg(Avis.note).label("note_moyenne"),
                func.count(Avis.id).label("nombre_avis"),
            )
            .select_from(Reservation)
            .join(Item)
            .outerjoin(Avis)
            .where(Item.owner_id == user_id, Reservation.statut == "terminee")
        )
        return self.db.execute(query).one()

    def en_cours(self, user_id, jour):
        preteur = Item.owner_id == user_id
        emprunteur = Reservation.borrower_id == user_id
        filtres = (
            or_(preteur, emprunteur),
            Reservation.statut == "active",
            Reservation.date_debut <= jour,
        )
        totaux = (
            select(
                func.count().filter(preteur).label("prets"),
                func.count().filter(emprunteur).label("emprunts"),
                func.count().filter(Reservation.date_fin < jour).label("retards"),
            )
            .select_from(Reservation)
            .join(Item)
            .where(*filtres)
        )
        retours = (
            select(
                Reservation.item_id, Item.titre, Reservation.date_fin, emprunteur.label("a_rendre")
            )
            .select_from(Reservation)
            .join(Item)
            .where(*filtres)
            .order_by(Reservation.date_fin, Reservation.id)
            .limit(5)
        )
        return self.db.execute(totaux).one(), self.db.execute(retours).mappings().all()

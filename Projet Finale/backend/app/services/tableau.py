from datetime import datetime
from decimal import Decimal
from zoneinfo import ZoneInfo

from app.repositories.tableau import TableauRepository


def aujourd_hui():
    return datetime.now(ZoneInfo("Europe/Paris")).date()


class TableauService:
    def __init__(self, tableau: TableauRepository):
        self.tableau = tableau

    def resume(self, user):
        jour = aujourd_hui()
        bilan = self.tableau.bilan_prets(user.id)
        activite, retours = self.tableau.en_cours(user.id, jour)
        return {
            "nom": user.display_name,
            "jour": jour,
            "annonces": self.tableau.annonces(user.id),
            "prets_termines": bilan.prets_termines,
            "prets_en_cours": activite.prets,
            "emprunts_en_cours": activite.emprunts,
            "retards": activite.retards,
            "revenus_estimes": bilan.revenus or Decimal("0.00"),
            "note_moyenne": bilan.note_moyenne,
            "nombre_avis": bilan.nombre_avis,
            "retours": retours,
        }

from datetime import date
from decimal import Decimal

from pydantic import BaseModel


class RetourRead(BaseModel):
    item_id: int
    titre: str
    date_fin: date
    a_rendre: bool


class TableauRead(BaseModel):
    nom: str
    jour: date
    annonces: int
    prets_termines: int
    prets_en_cours: int
    emprunts_en_cours: int
    retards: int
    revenus_estimes: Decimal
    note_moyenne: float | None
    nombre_avis: int
    retours: list[RetourRead]

from datetime import date
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

from app.schemas.avis import ReputationRead

Categorie = Literal[
    "Informatique", "Électronique", "Audiovisuel", "Outillage", "Matériel de laboratoire", "Autres"
]


class OwnerRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    display_name: str


class ItemCreate(BaseModel):
    model_config = ConfigDict(extra="ignore", str_strip_whitespace=True)
    titre: str = Field(min_length=3, max_length=120)
    categorie: Categorie = "Autres"
    description: str | None = Field(default=None, max_length=1000)
    tarif_jour: Decimal = Field(gt=0, max_digits=8, decimal_places=2, allow_inf_nan=False)
    disponible: bool = True


class ItemUpdate(BaseModel):
    model_config = ConfigDict(extra="ignore", str_strip_whitespace=True)
    titre: str | None = Field(default=None, min_length=3, max_length=120)
    categorie: Categorie | None = None
    description: str | None = Field(default=None, max_length=1000)
    tarif_jour: Decimal | None = Field(
        default=None, gt=0, max_digits=8, decimal_places=2, allow_inf_nan=False
    )
    disponible: bool | None = None

    @model_validator(mode="after")
    def reject_null_required(self):
        for name in self.model_fields_set - {"description"}:
            if getattr(self, name) is None:
                raise ValueError(f"{name} ne peut pas être null")
        return self


class ItemRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    owner_id: int
    titre: str
    categorie: Categorie
    description: str | None
    tarif_jour: Decimal
    disponible: bool
    owner: OwnerRead


class ItemDetail(ItemRead):
    reputation: ReputationRead


class ItemSearch(BaseModel):
    skip: int = Field(default=0, ge=0)
    limit: int = Field(default=20, ge=1, le=100)
    q: str | None = None
    categorie: Categorie | None = None
    disponible: bool | None = None
    date_debut: date | None = None
    date_fin: date | None = None

    @model_validator(mode="after")
    def check_dates(self):
        if (self.date_debut is None) != (self.date_fin is None):
            raise ValueError("Indiquez les deux dates du créneau.")
        if self.date_debut is not None and self.date_fin <= self.date_debut:
            raise ValueError("La fin doit être postérieure au début.")
        return self

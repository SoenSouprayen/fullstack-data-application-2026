from datetime import date
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator


class ReservationCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    item_id: int = Field(ge=1)
    date_debut: date
    date_fin: date

    @model_validator(mode="after")
    def check_dates(self):
        if self.date_fin <= self.date_debut:
            raise ValueError("La fin doit être postérieure au début.")
        return self


class ReservationRead(ReservationCreate):
    id: int
    statut: Literal["active", "annulee"]


class ReservationUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    statut: Literal["annulee"]

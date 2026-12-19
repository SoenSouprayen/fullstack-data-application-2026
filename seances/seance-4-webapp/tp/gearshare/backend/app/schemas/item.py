from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field, model_validator


class OwnerRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    display_name: str


class ItemCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    owner_id: int = Field(ge=1)
    titre: str = Field(min_length=3, max_length=120)
    description: str | None = Field(default=None, max_length=1000)
    tarif_jour: Decimal = Field(gt=0, max_digits=8, decimal_places=2, allow_inf_nan=False)
    disponible: bool = True


class ItemUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    owner_id: int | None = Field(default=None, ge=1)
    titre: str | None = Field(default=None, min_length=3, max_length=120)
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
    description: str | None
    tarif_jour: Decimal
    disponible: bool
    owner: OwnerRead

from pydantic import BaseModel, ConfigDict, Field, model_validator


class ItemCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    titre: str = Field(min_length=3, max_length=120)
    description: str | None = Field(default=None, max_length=1000)
    tarif_jour: float = Field(gt=0, allow_inf_nan=False)
    disponible: bool = True


class ItemRead(ItemCreate):
    id: int


class ItemUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    titre: str | None = Field(default=None, min_length=3, max_length=120)
    description: str | None = Field(default=None, max_length=1000)
    tarif_jour: float | None = Field(default=None, gt=0, allow_inf_nan=False)
    disponible: bool | None = None

    @model_validator(mode="after")
    def check_fields(self):
        for name, value in self.model_dump(exclude_unset=True).items():
            if name != "description" and value is None:
                raise ValueError(f"{name} ne peut pas être null")
        return self

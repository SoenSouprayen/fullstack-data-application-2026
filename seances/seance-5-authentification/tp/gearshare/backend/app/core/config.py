import secrets

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")
    database_url: str
    test_database_url: str | None = None
    sql_echo: bool = False
    jwt_secret: str = Field(min_length=32, repr=False)
    jwt_expire_minutes: int = Field(default=60, gt=0)

    @field_validator("jwt_secret", mode="before")
    @classmethod
    def local_secret(cls, value):
        if value == "GENERER_EN_LOCAL":
            return secrets.token_hex(32)
        return value


settings = Settings()

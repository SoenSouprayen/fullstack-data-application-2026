import pytest
from pydantic import ValidationError

from app.core.config import Settings


def test_secret_trop_court_refuse():
    with pytest.raises(ValidationError) as error:
        Settings(jwt_secret="trop-court")
    assert error.value.errors()[0]["loc"] == ("jwt_secret",)


def test_exemple_genere_une_cle_locale():
    a = Settings(jwt_secret="GENERER_EN_LOCAL")
    b = Settings(jwt_secret="GENERER_EN_LOCAL")
    assert len(bytes.fromhex(a.jwt_secret)) == 32
    assert a.jwt_secret != b.jwt_secret

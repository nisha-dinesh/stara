import pytest
from pydantic import ValidationError

from app.core.config import Settings

GOOD_URL = "postgresql://user:example@localhost:5432/db"


def test_rejects_unknown_environment():
    with pytest.raises(ValidationError):
        Settings(environment="banana", database_url=GOOD_URL, jwt_secret="x" * 32, _env_file=None)


def test_rejects_non_postgres_url():
    with pytest.raises(ValidationError):
        Settings(database_url="mysql://localhost/db", _env_file=None)


def test_adds_psycopg_driver():
    settings = Settings(database_url=GOOD_URL, jwt_secret="x" * 32, _env_file=None)
    assert settings.database_url.get_secret_value().startswith("postgresql+psycopg://")

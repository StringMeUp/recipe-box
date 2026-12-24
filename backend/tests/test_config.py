import pytest

from app.config import Settings


def make_settings(**values) -> Settings:
    # _env_file=None: only the values given here count, not the repo's .env
    return Settings(_env_file=None, **values)


@pytest.mark.parametrize(
    "given",
    [
        "postgres://app:app@db.example.com:5432/recipes",
        "postgresql://app:app@db.example.com:5432/recipes",
        "postgresql+psycopg://app:app@db.example.com:5432/recipes",
    ],
)
def test_database_url_uses_psycopg(given):
    settings = make_settings(database_url=given)

    assert settings.database_url == "postgresql+psycopg://app:app@db.example.com:5432/recipes"


def test_cors_origins_are_split_on_commas():
    settings = make_settings(
        database_url="postgresql+psycopg://app:app@localhost/recipes",
        cors_origins="http://localhost:5173, https://recipes.example.com,",
    )

    assert settings.cors_origin_list == ["http://localhost:5173", "https://recipes.example.com"]


def test_cors_origins_empty_allows_no_origin(monkeypatch):
    # _env_file=None skips .env, but real variables still count (CI sets one)
    monkeypatch.delenv("CORS_ORIGINS", raising=False)
    settings = make_settings(database_url="postgresql+psycopg://app:app@localhost/recipes")

    assert settings.cors_origin_list == []

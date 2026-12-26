import pytest

from app.core.security import get_jwt_secret_key
from app.main import get_cors_origins


def test_jwt_secret_uses_development_fallback_outside_production():
    assert get_jwt_secret_key("development", None) == "development-secret-key"


@pytest.mark.parametrize(
    "secret",
    [None, "", "too-short", "change-this-to-a-random-secret-key"],
)
def test_production_requires_explicit_strong_jwt_secret(secret):
    with pytest.raises(RuntimeError, match="Production requires"):
        get_jwt_secret_key("production", secret)


def test_production_accepts_explicit_strong_jwt_secret():
    secret = "a-local-test-secret-with-more-than-32-characters"

    assert get_jwt_secret_key("production", secret) == secret


def test_development_cors_defaults_to_local_expo_origins(monkeypatch):
    monkeypatch.setenv("APP_ENV", "development")
    monkeypatch.delenv("CORS_ALLOWED_ORIGINS", raising=False)

    assert "http://localhost:8081" in get_cors_origins()


def test_production_cors_requires_explicit_allowlist(monkeypatch):
    monkeypatch.setenv("APP_ENV", "production")
    monkeypatch.delenv("CORS_ALLOWED_ORIGINS", raising=False)

    with pytest.raises(RuntimeError, match="CORS_ALLOWED_ORIGINS"):
        get_cors_origins()


def test_cors_rejects_wildcard_origins(monkeypatch):
    monkeypatch.setenv("APP_ENV", "development")
    monkeypatch.setenv("CORS_ALLOWED_ORIGINS", "*")

    with pytest.raises(RuntimeError, match="must not contain"):
        get_cors_origins()


def test_cors_uses_configured_origins(monkeypatch):
    monkeypatch.setenv("APP_ENV", "production")
    monkeypatch.setenv(
        "CORS_ALLOWED_ORIGINS",
        "https://dating.example, https://admin.example ",
    )

    assert get_cors_origins() == [
        "https://dating.example",
        "https://admin.example",
    ]

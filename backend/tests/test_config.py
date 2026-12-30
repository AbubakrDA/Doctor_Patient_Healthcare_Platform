import pytest

from app.core.config import Settings, validate_settings


def test_development_allows_default_secret():
    s = Settings(APP_ENV="development", SECRET_KEY="dev-secret-change-me")
    validate_settings(s)  # should not raise


def test_production_rejects_default_secret():
    s = Settings(APP_ENV="production", SECRET_KEY="dev-secret-change-me")
    with pytest.raises(RuntimeError):
        validate_settings(s)


def test_production_rejects_short_secret():
    s = Settings(APP_ENV="production", SECRET_KEY="short")
    with pytest.raises(RuntimeError):
        validate_settings(s)


def test_production_accepts_strong_secret():
    s = Settings(APP_ENV="production", SECRET_KEY="x" * 40)
    validate_settings(s)  # should not raise

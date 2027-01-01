from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    APP_ENV: str = "development"
    APP_NAME: str = "doctor-patient-healthcare-platform"
    SECRET_KEY: str = "dev-secret-change-me"
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30

    DATABASE_URL: str = "sqlite:///./healthcare.db"
    REDIS_URL: str = "redis://localhost:6379/0"
    CORS_ORIGINS: str = "http://localhost:5173,http://127.0.0.1:5173"

    RATE_LIMIT_BACKEND: str = "memory"  # "memory" or "redis"
    RATE_LIMIT_FAIL_CLOSED: bool = True
    LOGIN_RATE_LIMIT: int = 5
    LOGIN_RATE_LIMIT_WINDOW_SECONDS: int = 60
    REGISTER_RATE_LIMIT: int = 5
    REGISTER_RATE_LIMIT_WINDOW_SECONDS: int = 60

    COOKIE_SECURE: bool = False
    COOKIE_SAMESITE: str = "lax"
    COOKIE_DOMAIN: str | None = None
    ACCESS_COOKIE_NAME: str = "access_token"
    CSRF_COOKIE_NAME: str = "csrf_token"
    CSRF_HEADER_NAME: str = "X-CSRF-Token"

    STORAGE_PROVIDER: str = "local"
    LOCAL_STORAGE_PATH: str = "./storage"

    LOG_LEVEL: str = "info"


# Secrets that must never be used in production.
FORBIDDEN_PRODUCTION_SECRETS = {
    "dev-secret-change-me",
    "change-me-in-production",
    "change-me",
    "secret",
    "changeme",
    "test-secret-change-in-production",
}


def validate_settings(settings: Settings) -> None:
    """Validate settings; fail safely for production without printing secrets."""
    env = (settings.APP_ENV or "").lower()
    if env in ("production", "prod"):
        secret = settings.SECRET_KEY or ""
        if (
            not secret
            or len(secret) < 32
            or secret in FORBIDDEN_PRODUCTION_SECRETS
            or "change-me" in secret.lower()
        ):
            raise RuntimeError(
                "Invalid SECRET_KEY for production. "
                "Set a strong random SECRET_KEY (minimum 32 characters)."
            )


settings = Settings()
validate_settings(settings)

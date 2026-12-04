from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    site_name: str = "Nerdifica"
    cors_origins: list[str] = ["http://localhost:3000"]
    # Interactive docs (/docs, /redoc, /openapi.json) are off unless asked for
    # (DOCS_ENABLED=true in local development).
    docs_enabled: bool = False


settings = Settings()

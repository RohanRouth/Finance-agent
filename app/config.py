from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # App
    app_env: str = "development"
    app_host: str = "0.0.0.0"
    app_port: int = 8000
    secret_key: str = "dev-secret-key-change-in-production"

    # Database (async driver — used by FastAPI app)
    database_url: str = "postgresql+asyncpg://localhost/finance_dev"

    # Database (sync driver — used by Alembic migrations only)
    sync_database_url: str = "postgresql+psycopg2://localhost/finance_dev"

    # Test databases
    test_database_url: str = "postgresql+asyncpg://localhost/finance_test"
    test_sync_database_url: str = "postgresql+psycopg2://localhost/finance_test"

    # Plaid
    plaid_client_id: str = ""
    plaid_secret: str = ""
    plaid_env: str = "sandbox"
    plaid_webhook_url: str = ""

    # Google Sheets
    google_service_account_json: str = "{}"
    google_spreadsheet_id: str = ""

    # OpenAI (added in M7)
    openai_api_key: str = ""
    openai_model: str = "gpt-4o-mini"

    # Twilio (added in M8)
    twilio_account_sid: str = ""
    twilio_auth_token: str = ""
    twilio_whatsapp_from: str = ""

    # Budget behavior
    include_pending_in_budget: bool = False

    @property
    def is_development(self) -> bool:
        return self.app_env == "development"


@lru_cache
def get_settings() -> Settings:
    return Settings()

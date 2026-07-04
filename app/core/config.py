from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "Nexus Real-Time Chat"
    database_url: str = "sqlite:///./chat_app.db"
    redis_url: str = "redis://localhost:6379/0"
    redis_enabled: bool = True
    secret_key: str = "change-this-secret-key-in-production"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    message_history_limit: int = 50

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")


_settings = Settings()


def get_settings() -> Settings:
    return _settings

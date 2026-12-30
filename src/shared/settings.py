from pathlib import Path

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=Path(__file__).resolve().parents[2] / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    openai_api_key: SecretStr | None = None
    openai_chat_model: str = "gpt-6-luna"
    database_url: SecretStr | None = None
    mcp_sse_url: str = "http://127.0.0.1:8001/sse"
    slack_signing_secret: SecretStr | None = None
    langfuse_public_key: str = ""
    langfuse_secret_key: SecretStr | None = None
    langfuse_base_url: str = ""


settings = Settings()

from functools import lru_cache
from pathlib import Path

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict

BACKEND_DIR = Path(__file__).resolve().parent.parent


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=BACKEND_DIR / ".env", extra="ignore")

    openai_api_key: SecretStr = SecretStr("")
    openai_model: str = "gpt-6-luna"
    openai_base_url: str | None = None
    openai_timeout_seconds: float = 60
    max_output_tokens: int = 4096
    max_tool_rounds: int = 5
    history_limit: int = 30

    database_url: str = f"sqlite:///{(BACKEND_DIR / 'miniagent.db').as_posix()}"
    cookie_secure: bool = False


@lru_cache
def get_settings() -> Settings:
    return Settings()

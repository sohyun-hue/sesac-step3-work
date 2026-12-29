
from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict

from app.core.database import PROJECT_DIR


def find_env_file():
    for directory in (PROJECT_DIR, *PROJECT_DIR.parents):
        candidate = directory / ".env"
        if candidate.is_file():
            return candidate
    return None


class Settings(BaseSettings):
    model_config = SettingsConfigDict(extra="ignore")
    upstage_api_key: SecretStr | None = None


def get_settings():
    return Settings(_env_file=find_env_file(), _env_file_encoding="utf-8")

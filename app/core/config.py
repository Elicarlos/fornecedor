from pydantic_settings import BaseSettings
from functools import lru_cache

class Settings(BaseSettings):
    app_name: str = "Fornecedor API"
    database_url: str
    secret_key: str
    admin_email: str
    allowed_hosts: list = ["*"]
    debug: bool = False

    class Config:
        env_file = ".env"

@lru_cache()
def get_settings() -> Settings:
    return Settings()



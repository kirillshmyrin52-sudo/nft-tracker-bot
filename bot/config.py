from pydantic_settings import BaseSettings
from typing import List


class Settings(BaseSettings):
    BOT_TOKEN: str
    ADMIN_IDS: List[int] = []

    TONAPI_KEY: str = ""
    ALCHEMY_API_KEY: str = ""
    MORALIS_API_KEY: str = ""

    DATABASE_URL: str = "sqlite+aiosqlite:///./nft_tracker.db"
    REDIS_URL: str = "redis://localhost:6379/0"

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


settings = Settings()

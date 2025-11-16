from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import Optional


class Settings(BaseSettings):
    # Database Settings
    POSTGRES_USER: str
    POSTGRES_PASSWORD: str
    POSTGRES_HOST: str
    POSTGRES_PORT: int
    POSTGRES_DB: str

    # FastAPI Settings
    PROJECT_NAME: str = "FastAPI Banking Project"

    # Groq API Key
    GROQ_API_KEY: str
    # Geoapify API Key
    GEOAPIFY_API_KEY: str

    ALPHA_VANTAGE_API_KEY: str

    @property
    def DATABASE_URL(self) -> str:
        # Using asyncpg driver for asynchronous SQLAlchemy
        return (
            f"postgresql+asyncpg://{self.POSTGRES_USER}:{self.POSTGRES_PASSWORD}@{self.POSTGRES_HOST}:"
            f"{self.POSTGRES_PORT}/{self.POSTGRES_DB}"
        )

    model_config = SettingsConfigDict(
        env_file=".env",
        extra="ignore"
    )


settings = Settings()

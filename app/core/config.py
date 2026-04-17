from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    """Application settings."""

    APP_NAME: str = "BrokeAlert"
    DATABASE_URL: str 

    class Config:
        """Configuration for the settings."""

        env_file = ".env"
        env_file_encoding = "utf-8"
settings = Settings()

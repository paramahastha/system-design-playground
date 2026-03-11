"""Application configuration loaded from environment variables."""

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # Database
    database_url: str = "postgresql+asyncpg://sdp:sdp_dev_password@postgres:5432/system_design_playground"

    # Redis
    redis_url: str = "redis://redis:6379/0"

    # Auth
    jwt_secret: str = "change-me-in-production"
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 30

    # Simulation Engine
    simulation_engine_url: str = "http://simulation-engine:8001"

    class Config:
        env_file = ".env"


settings = Settings()

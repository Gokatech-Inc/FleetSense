from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    DATABASE_URL: str = "postgresql+asyncpg://fleetsense:fleetsense@localhost:5432/fleetsense"
    REDIS_URL: str = "redis://localhost:6379"
    SECRET_KEY: str = "dev-secret-key"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60
    MQTT_BROKER_HOST: str = "localhost"
    MQTT_BROKER_PORT: int = 1883

    ANOMALY_CONTAMINATION: float = 0.1
    FAILURE_PROB_THRESHOLD: float = 0.7

    class Config:
        env_file = ".env"


settings = Settings()

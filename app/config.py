from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env", env_file_encoding="utf-8", extra="ignore"
    )

    KAFKA_BOOTSTRAP_SERVERS: str = "localhost:9092"
    KAFKA_GROUP_ID: str = "notification-service"
    KAFKA_TOPICS: str = "task.created,task.assigned"

    SENDGRID_API_KEY: str = ""
    SENDGRID_FROM_EMAIL: str = "noreply@taskapp.com"

    FLASK_PORT: int = 5001

    @property
    def kafka_topics_list(self) -> list[str]:
        return [t.strip() for t in self.KAFKA_TOPICS.split(",")]


settings = Settings()

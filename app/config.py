"""Application configuration using pydantic-settings."""
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    # Telegram
    TELEGRAM_BOT_TOKEN: str

    # Groq API
    GROQ_API_KEY: str

    # Database
    DATABASE_PATH: str = "data/expenses.db"

    # App
    DEFAULT_CURRENCY: str = "EUR"
    LOG_LEVEL: str = "INFO"

    # Security
    ALLOWED_USER_IDS: str  # Comma-separated user IDs

    class Config:
        env_file = ".env"
        case_sensitive = True

    @property
    def allowed_user_ids_list(self) -> list[int]:
        """Parse ALLOWED_USER_IDS into a list of integers."""
        return [int(uid.strip()) for uid in self.ALLOWED_USER_IDS.split(",") if uid.strip()]


# Global settings instance
settings = Settings()


# Expense categories - exactly 12, do not modify without user request
CATEGORIES = [
    "Food & Drinks",
    "Transport",
    "Cigarettes",
    "Subscriptions",
    "Shopping",
    "Entertainment",
    "Housing",
    "Health",
    "Education",
    "Travel",
    "Gifts",
    "Other"
]

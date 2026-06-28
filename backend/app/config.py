import os
from dotenv import load_dotenv

load_dotenv()


def _normalize_db_url(url: str) -> str:
    """Render/Heroku-style Postgres URLs sometimes use the 'postgres://'
    scheme, which SQLAlchemy's psycopg2 dialect no longer accepts."""
    if url.startswith("postgres://"):
        return url.replace("postgres://", "postgresql://", 1)
    return url


class Settings:
    database_url: str = _normalize_db_url(
        os.getenv("DATABASE_URL", "postgresql://postgres:postgres@localhost:5432/interview_db")
    )

    frontend_url_raw: str = os.getenv("FRONTEND_URL", "http://localhost:5173")

    groq_api_key: str = os.getenv("GROQ_API_KEY", "")
    groq_model: str = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")

    default_duration_seconds: int = int(os.getenv("DEFAULT_DURATION_SECONDS", "1800"))

    @property
    def allowed_origins(self) -> list[str]:
        if self.frontend_url_raw.strip() == "*":
            return ["*"]
        return [o.strip() for o in self.frontend_url_raw.split(",") if o.strip()]


settings = Settings()

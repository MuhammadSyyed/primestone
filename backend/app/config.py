from pathlib import Path

from pydantic import field_validator
from pydantic_settings import BaseSettings

BACKEND_DIR = Path(__file__).resolve().parent.parent


class Settings(BaseSettings):
    SITE_NAME: str = "PrimeStone Property Solutions"
    SITE_TAGLINE: str = "Manchester's Most Accommodating Estate Agent"
    SITE_ADDRESS: str = ""
    SITE_PHONE: str = "+447477656162"
    SITE_EMAIL: str = ""
    SITE_ESTABLISHED: int = 0
    SITE_ASSOCIATE_OFFICES: str = "Middleton, Blackley, Crumpsall"
    SITE_OMBUDSMAN: str = "The Property Ombudsman (D7641)"
    SITE_CMP: str = "CMP (CMP003595)"

    SECRET_KEY: str = "estate-agency-dev-secret-change-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24
    DATABASE_URL: str = "sqlite:///./estate.db"
    CORS_ORIGINS: str = (
        "http://localhost:8000,http://127.0.0.1:8000,"
        "http://localhost:5173,http://127.0.0.1:5173"
    )

    @field_validator("DATABASE_URL")
    @classmethod
    def resolve_sqlite_path(cls, value: str) -> str:
        prefix = "sqlite:///"
        if not value.startswith(prefix) or value.startswith("sqlite:////"):
            return value
        raw_path = value[len(prefix) :]
        db_path = Path(raw_path)
        if not db_path.is_absolute():
            db_path = (BACKEND_DIR / db_path).resolve()
        return f"sqlite:///{db_path.as_posix()}"

    @property
    def cors_origin_list(self) -> list[str]:
        return [o.strip() for o in self.CORS_ORIGINS.split(",") if o.strip()]


settings = Settings()

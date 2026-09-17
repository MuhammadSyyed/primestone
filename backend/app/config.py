from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    SITE_NAME: str = "PrimeStone Property Solutions"
    SITE_TAGLINE: str = "North Manchester's Most Accommodating Estate Agent"
    SITE_ADDRESS: str = "39 Bury New Road, Prestwich, Manchester, M25 9JY"
    SITE_PHONE: str = "0161 798 8000"
    SITE_EMAIL: str = "enquiries@primestone.local"
    SITE_ESTABLISHED: int = 1952
    SITE_ASSOCIATE_OFFICES: str = "Middleton, Blackley, Crumpsall"
    SITE_OMBUDSMAN: str = "The Property Ombudsman (D7641)"
    SITE_CMP: str = "CMP (CMP003595)"

    SECRET_KEY: str = "estate-agency-dev-secret-change-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24
    DATABASE_URL: str = "sqlite:///./estate.db"
    CORS_ORIGINS: str = "http://localhost:5173,http://127.0.0.1:5173"

    @property
    def cors_origin_list(self) -> list[str]:
        return [o.strip() for o in self.CORS_ORIGINS.split(",") if o.strip()]


settings = Settings()

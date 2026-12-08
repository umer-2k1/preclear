from functools import lru_cache
from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

ROOT = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    """All config comes from the repo-root .env. Missing values fail at startup."""

    model_config = SettingsConfigDict(env_file=ROOT / ".env", extra="ignore")

    database_url: str
    opencode_api_key: str
    opencode_base_url: str = "https://opencode.ai/inference/go/openai/v1"
    stedi_api_key: str
    stedi_base_url: str = "https://healthcare.us.stedi.com/2024-04-01"
    epic_client_id: str
    epic_kid: str
    epic_private_key_path: Path | None = None
    epic_private_key: str = ""  # PEM text; used on hosts with no key file (SPEC-017)
    epic_jwks_url: str
    epic_token_url: str
    epic_fhir_base: str
    hapi_fhir_base: str = "https://hapi.fhir.org/baseR4"
    pas_base_url: str = "http://localhost:8080/mock/pas"  # D-022 mock; a real PAS endpoint would go here
    # SPEC-009 fictional payer portal (mock, in this API). Test login only, not a real account.
    portal_base_url: str = "http://localhost:8080/portal"
    portal_user: str = "riverside.staff"
    portal_password: str = "demo-portal"
    screenshots_dir: Path = Field(default=ROOT / "api" / "data" / "screenshots")
    llm_roles_file: Path = Field(default=ROOT / "api" / "llm_roles.yaml")
    # SPEC-017 deploy: extra CORS origins (comma list) and a key for write actions. Empty means off.
    cors_origins: str = ""
    demo_key: str = ""

    @property
    def sqlalchemy_url(self) -> str:
        # Neon gives postgresql://...; SQLAlchemy needs the psycopg3 driver name.
        return self.database_url.replace("postgresql://", "postgresql+psycopg://", 1)


@lru_cache
def get_settings() -> Settings:
    s = Settings()
    if s.epic_private_key_path:
        s.epic_private_key_path = s.epic_private_key_path.expanduser()
    return s

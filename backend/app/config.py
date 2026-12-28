from functools import lru_cache
from os import getenv

from dotenv import load_dotenv
from pydantic import BaseModel, Field


class Settings(BaseModel):
    app_name: str = "irctc_assistant"
    assistant_mode: str = Field(default="mock", pattern="^(mock|adk)$")
    google_api_key: str | None = None
    google_genai_use_vertexai: bool = False
    google_cloud_project: str | None = None
    google_cloud_location: str = "us-central1"
    google_model: str = "gemini-2.5-flash-lite"
    irctc_dev_api_key: str | None = None
    irctc_base_url: str = "https://api.irctc.dev/api/v1"
    mock_external_apis: bool = True
    cache_ttl_seconds: int = 300
    cache_path: str = "backend/data/cache.sqlite3"
    cors_origins: list[str] = ["http://localhost:5173"]

    @classmethod
    def from_env(cls) -> "Settings":
        load_dotenv()
        origins = getenv("CORS_ORIGINS", "http://localhost:5173")
        return cls(
            assistant_mode=getenv("ASSISTANT_MODE", "mock"),
            google_api_key=getenv("GOOGLE_API_KEY"),
            google_genai_use_vertexai=getenv("GOOGLE_GENAI_USE_VERTEXAI", "").lower()
            in {"1", "true", "yes"},
            google_cloud_project=getenv("GOOGLE_CLOUD_PROJECT"),
            google_cloud_location=getenv("GOOGLE_CLOUD_LOCATION", "us-central1"),
            google_model=getenv("GOOGLE_MODEL", "gemini-2.5-flash-lite"),
            irctc_dev_api_key=getenv("IRCTC_DEV_API_KEY"),
            irctc_base_url=getenv("IRCTC_BASE_URL", "https://api.irctc.dev/api/v1"),
            mock_external_apis=getenv("MOCK_EXTERNAL_APIS", "true").lower()
            in {"1", "true", "yes"},
            cache_ttl_seconds=int(getenv("CACHE_TTL_SECONDS", "300")),
            cache_path=getenv("CACHE_PATH", "backend/data/cache.sqlite3"),
            cors_origins=[origin.strip() for origin in origins.split(",") if origin.strip()],
        )


@lru_cache
def get_settings() -> Settings:
    return Settings.from_env()

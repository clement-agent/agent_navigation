from dataclasses import dataclass
import os


@dataclass(frozen=True)
class Settings:
    app_name: str = os.getenv("APP_NAME", "AI Navigation SaaS")
    api_prefix: str = os.getenv("API_PREFIX", "/api")
    frontend_dir: str = os.getenv("FRONTEND_DIR", "frontend")
    openai_api_key: str | None = os.getenv("OPENAI_API_KEY")
    google_maps_api_key: str | None = os.getenv("GOOGLE_MAPS_API_KEY")
    google_places_api_key: str | None = os.getenv("GOOGLE_PLACES_API_KEY")


settings = Settings()

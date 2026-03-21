from pathlib import Path

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    storage_dir: str | None = None
    model_cache_dir: str | None = None
    public_base_url: str = "http://localhost:8000"
    cors_origins: str = "http://localhost:3000"  # comma-separated
    cors_origin_regex: str | None = r"https://.*\.vercel\.app"

    @property
    def resolved_storage_dir(self) -> str:
        if self.storage_dir:
            return self.storage_dir
        return str(Path(__file__).resolve().parents[3] / ".data" / "files")

    @property
    def resolved_model_cache_dir(self) -> str:
        if self.model_cache_dir:
            return self.model_cache_dir
        return str(Path(self.resolved_storage_dir) / "models")

    @property
    def cors_origin_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]


settings = Settings()

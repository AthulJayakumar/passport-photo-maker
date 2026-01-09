from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    storage_dir: str = "/data"
    public_base_url: str = "http://localhost:8000"
    cors_origins: str = "http://localhost:3000"  # comma-separated

    @property
    def cors_origin_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]


settings = Settings()

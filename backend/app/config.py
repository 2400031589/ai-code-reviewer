from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

# backend/ directory
BASE_DIR = Path(__file__).resolve().parent.parent
DEFAULT_DB_PATH = BASE_DIR / "data" / "app.db"
DEFAULT_WORKSPACES_DIR = BASE_DIR / "data" / "workspaces"


class Settings(BaseSettings):
    """Application settings. Values can be overridden with ACR_* environment variables."""

    app_name: str = "AI Code Reviewer"
    debug: bool = False
    db_path: Path = DEFAULT_DB_PATH
    workspaces_dir: Path = DEFAULT_WORKSPACES_DIR
    cors_origins: list[str] = ["http://localhost:5173"]
    # Only these client IPs may use the API. Default: this computer only.
    allowed_ips: list[str] = ["127.0.0.1", "::1"]

    model_config = SettingsConfigDict(
        env_file=".env",
        env_prefix="ACR_",
        extra="ignore",
    )


settings = Settings()
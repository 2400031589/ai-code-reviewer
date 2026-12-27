from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

# backend/ directory
BASE_DIR = Path(__file__).resolve().parent.parent
DEFAULT_DB_PATH = BASE_DIR / "data" / "app.db"
DEFAULT_WORKSPACES_DIR = BASE_DIR / "data" / "workspaces"


class Settings(BaseSettings):
    """Application settings. Values can be overridden with ACR_* environment variables."""

    app_name: str = "AI Code Reviewer"
    debug: bool = False                      # True enables /docs locally
    db_path: Path = DEFAULT_DB_PATH
    workspaces_dir: Path = DEFAULT_WORKSPACES_DIR
    cors_origins: list[str] = ["http://localhost:5173"]
    # "*" means any client IP may connect. Device approval and login are then the real gate.
    allowed_ips: list[str] = ["127.0.0.1", "::1"]
    require_login: bool = True               # every API call needs an approved device and a session
    cookie_secure: bool = False              # set True when the site runs over HTTPS
    session_hours: int = 12

    model_config = SettingsConfigDict(
        env_file=".env",
        env_prefix="ACR_",
        extra="ignore",
    )


settings = Settings()
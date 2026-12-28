import os
import tempfile
from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """All limits come from environment variables (see .env.example)."""

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    storage_dir: Path = Path(tempfile.gettempdir()) / "fileqora"
    cors_origins: str = "http://localhost:3000"
    max_file_mb: int = 50
    max_total_mb: int = 100
    max_files: int = 20
    max_pages: int = 300
    max_image_megapixels: int = 50
    job_timeout_seconds: int = 180
    max_concurrent_jobs: int = 2
    max_pending_jobs: int = 20
    max_stored_jobs: int = 60  # oldest finished results are dropped beyond this
    enable_api_docs: bool = False  # /docs and /openapi.json, for local development only
    # Header holding the visitor's real IP, set by a trusted proxy. Render sits behind Cloudflare.
    client_ip_header: str = "cf-connecting-ip" if os.environ.get("RENDER") else ""
    retention_minutes: int = 60
    cleanup_interval_minutes: int = 15
    rate_limit_per_minute: int = 20
    enable_legacy_office: bool = False  # .doc/.xls/.ppt cannot be inspected safely
    enable_pdf_to_word: bool = True  # uses pdf2docx -> PyMuPDF (AGPL)


@lru_cache
def get_settings() -> Settings:
    return Settings()

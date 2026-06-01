from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

BACKEND_ROOT = Path(__file__).resolve().parents[2]
PROJECT_ROOT = BACKEND_ROOT.parent


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=str(BACKEND_ROOT / ".env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    database_url: str = f"sqlite:///{(BACKEND_ROOT / 'data' / 'inventory.db').as_posix()}"
    invoices_root: str = str(PROJECT_ROOT / "INWARD SHIPMENTS")
    api_host: str = "0.0.0.0"
    api_port: int = 8000
    log_level: str = "INFO"
    cors_origins: str = "http://localhost:3000,http://127.0.0.1:3000"
    poppler_path: str | None = None
    tesseract_cmd: str | None = None
    ocr_dpi: int = 200

    @property
    def invoices_path(self) -> Path:
        return Path(self.invoices_root).expanduser().resolve()

    @property
    def cors_origin_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]


def _default_poppler_path() -> str | None:
    import shutil
    from pathlib import Path

    if shutil.which("pdfinfo"):
        return None
    for candidate in (
        "/opt/homebrew/opt/poppler/bin",
        "/usr/local/opt/poppler/bin",
    ):
        if Path(candidate, "pdfinfo").exists():
            return candidate
    return None


@lru_cache
def get_settings() -> Settings:
    s = Settings()
    if s.poppler_path is None:
        return s.model_copy(update={"poppler_path": _default_poppler_path()})
    return s

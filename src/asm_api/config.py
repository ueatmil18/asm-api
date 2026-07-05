from __future__ import annotations

from dataclasses import dataclass
import os
from pathlib import Path


APP_NAME = "asm-api"
APP_VERSION = "0.1.0"


@dataclass(slots=True, frozen=True)
class Settings:
    project_root: Path
    exports_dir: Path
    cors_origins: tuple[str, ...]


DEFAULT_CORS_ORIGINS = (
    "http://127.0.0.1:5173",
    "http://localhost:5173",
)


def load_settings(project_root: str | Path | None = None) -> Settings:
    raw_root = project_root or os.environ.get("ASM_API_PROJECT_ROOT")
    root = (
        Path(raw_root).expanduser().resolve()
        if raw_root is not None
        else Path(__file__).resolve().parents[2]
    )
    exports_dir = root / "exports"
    exports_dir.mkdir(parents=True, exist_ok=True)
    cors_origins = _parse_cors_origins(os.environ.get("ASM_API_CORS_ORIGINS"))
    return Settings(project_root=root, exports_dir=exports_dir, cors_origins=cors_origins)


def _parse_cors_origins(raw_value: str | None) -> tuple[str, ...]:
    if raw_value is None or not raw_value.strip():
        return DEFAULT_CORS_ORIGINS
    origins = tuple(part.strip() for part in raw_value.split(",") if part.strip())
    return origins or DEFAULT_CORS_ORIGINS

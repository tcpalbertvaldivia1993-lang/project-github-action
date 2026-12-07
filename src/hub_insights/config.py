"""Configuración leída de variables de entorno (o de un archivo .env en local).

En GitHub Actions estas mismas variables llegarán desde `secrets` y `vars` (cap. 6).
"""

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parents[2]


@dataclass(frozen=True)
class Settings:
    database_url: str | None
    hf_token: str | None
    hf_limit: int


def get_settings() -> Settings:
    # override=False: una variable ya definida en el entorno (p. ej. en CI) tiene prioridad
    load_dotenv(PROJECT_ROOT / ".env", override=False)
    return Settings(
        database_url=os.getenv("DATABASE_URL") or None,
        hf_token=os.getenv("HF_TOKEN") or None,
        hf_limit=int(os.getenv("HF_LIMIT") or 500),
    )

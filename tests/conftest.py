import json
from pathlib import Path

import pytest

FIXTURES = Path(__file__).parent / "fixtures"


@pytest.fixture
def page1() -> list[dict]:
    return json.loads((FIXTURES / "models_page1.json").read_text(encoding="utf-8"))


@pytest.fixture
def page2() -> list[dict]:
    return json.loads((FIXTURES / "models_page2.json").read_text(encoding="utf-8"))


@pytest.fixture(autouse=True)
def no_real_database(monkeypatch):
    """Los tests unitarios nunca deben tocar Neon aunque exista un .env local."""
    monkeypatch.setenv("DATABASE_URL", "")

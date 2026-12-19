import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))


import pytest


@pytest.fixture(autouse=True)
def _isolated_env(tmp_path, monkeypatch):
    """Each test gets its own radar DB and never calls an LLM."""
    monkeypatch.setenv("HUBI_RADAR_DB", str(tmp_path / "radar.sqlite"))
    monkeypatch.setenv("HUBI_LLM", "0")
    monkeypatch.delenv("HUBI_STORE_REDACTED_TEXT", raising=False)
    yield

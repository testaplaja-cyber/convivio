import os
import pytest


@pytest.fixture(autouse=True)
def headless_env(monkeypatch):
    """Ensure SDL runs headless in CI/test environments."""
    monkeypatch.setenv("SDL_VIDEODRIVER", "dummy")
    monkeypatch.setenv("SDL_AUDIODRIVER", "dummy")
    yield

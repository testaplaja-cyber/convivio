import pytest


@pytest.fixture(autouse=True)
def headless_env(monkeypatch):
    """Ensure SDL runs headless in CI/test environments."""
    monkeypatch.setenv("SDL_VIDEODRIVER", "dummy")
    monkeypatch.setenv("SDL_AUDIODRIVER", "dummy")
    yield


from types import SimpleNamespace
from typing import Any


class MinimalGame:
    """A minimal GameProtocol-conforming test double used by tests needing a game object.

    This implements only a small subset expected by current tests; expand as needed.
    """

    def __init__(self) -> None:
        # lightweight attributes commonly accessed by tests
        self.time = SimpleNamespace(day=0, minutes=0.0)
        self.lottery = SimpleNamespace(
            has_ticket=False,
            numbers=[],
            winning_numbers=[],
            total_spent=0.0,
            total_won=0.0,
            last_draw_day=-1,
        )
        self.bank = SimpleNamespace(
            saldo=0.0, earn=lambda *a, **k: None, spend=lambda *a, **k: True
        )

    # Provide minimal queue_popup used by some systems
    def queue_popup(
        self, title: str, lines: list[str], choices: Any = None
    ) -> None:  # pragma: no cover - test helper
        return None


@pytest.fixture
def minimal_game() -> Any:
    return MinimalGame()

import os
import time
from entrypoint import bootstrap_logging

from main import Game


def test_smoke_headless_run():
    # Ensure headless env vars
    os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
    os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

    # Minimal bootstrap logging
    bootstrap_logging()

    # Create a Game instance and run a few frames via run_with_intents
    g = Game.__new__(Game)
    # minimal init of attributes used by run_with_intents
    g.real_elapsed = 0.0
    class T: pass
    g.time = T()
    g.time.minutes = 0.0
    g.systems_registry = type("S", (), {"update_all": lambda self, game, dt: []})()
    g.intent_router = type("R", (), {"apply_batch": lambda self, intents: None})()

    # Run small number of frames and ensure no exceptions
    intents = g.run_with_intents(frames=5)
    assert isinstance(intents, list)

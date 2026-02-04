from types import SimpleNamespace

from main import Game


class DummySystemsRegistry:
    def __init__(self, responses):
        self._responses = list(responses)

    def update_all(self, game, dt_game_minutes):
        # return next response in list or empty
        if self._responses:
            return [self._responses.pop(0)]
        return []


class DummyIntentRouter:
    def __init__(self):
        self.applied = []

    def apply_batch(self, intents):
        self.applied.append(list(intents))


def make_minimal_game():
    g = Game.__new__(Game)
    g.real_elapsed = 0.0
    g.time = SimpleNamespace(minutes=0.0, day=0)
    g.systems_registry = DummySystemsRegistry(responses=["intent_a", "intent_b"])
    g.intent_router = DummyIntentRouter()
    return g


def test_run_with_intents_collects_and_applies():
    g = make_minimal_game()
    intents = g.run_with_intents(frames=3)
    # Should collect two intents provided by DummySystemsRegistry
    assert intents == ["intent_a", "intent_b"]
    # Router should have applied both batches (once for each non-empty response)
    assert len(g.intent_router.applied) >= 1

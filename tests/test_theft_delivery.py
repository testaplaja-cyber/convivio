import random

from main import Game
from models.intents import IntentType


def test_npc_spesa_arrival_and_transfer():
    game = Game()

    # pick an existing NPC owner from initialized npc_states
    npc_states = getattr(game, "npc_system", None).npc_states
    assert npc_states, "No NPCs initialized in game"
    owner = npc_states[0].character.name

    # ensure owner has wallet to pay (large amount to avoid insufficient funds)
    game.person_wallets = getattr(game, "person_wallets", {})
    game.person_wallets[owner] = 100000.0

    spesa_items = [("Latte", 1), ("Pane", 2)]
    ok = game.delivery_system.start_spesa_delivery(owner=owner, spesa_items=spesa_items)
    assert ok

    # locate pending delivery
    pending = [d for d in getattr(game, "pending_deliveries", []) if d.owner == owner]
    assert pending, "Pending delivery not created for owner"
    d = pending[0]

    # fast-forward real time to arrival
    game.real_elapsed = d.ordered_at_real + d.eta_real
    intents = game.run_with_intents(frames=1)

    assert any(
        i.intent_type == IntentType.DELIVERY_ARRIVED and i.payload.get("owner") == owner
        for i in intents
    ), "DELIVERY_ARRIVED intent for owner not found"

    # IntentRouter should have transferred spesa into person_spesa
    assert owner in getattr(game, "person_spesa", {}), "person_spesa not populated for owner"
    assert len(game.person_spesa[owner]) >= 1


def test_player_steal_from_pending():
    game = Game()
    npc_states = getattr(game, "npc_system", None).npc_states
    assert len(npc_states) >= 1
    owner = npc_states[0].character.name
    game.person_wallets = getattr(game, "person_wallets", {})
    game.person_wallets[owner] = 100000.0

    # create and arrive a spesa delivery
    spesa_items = [("Pane", 1)]
    assert game.delivery_system.start_spesa_delivery(owner=owner, spesa_items=spesa_items)
    d = next(d for d in game.pending_deliveries if d.owner == owner)
    # simulate rider arrived at door but intents not yet routed (stays pickable)
    d.arrived = True

    # force random discovery to be False to make test deterministic
    real_random = random.random
    random.random = lambda: 0.99
    try:
        res = game.attempt_steal_from_pending(owner)
    finally:
        random.random = real_random

    assert res is True
    # stolen item should now be in player's fridge with owner attribute
    assert any(getattr(it, "owner", None) == owner for it in game.fridge.items)


def test_npc_steal_from_person_spesa():
    game = Game()
    npc_states = getattr(game, "npc_system", None).npc_states
    assert len(npc_states) >= 2, "Need at least two NPCs for this test"

    thief = npc_states[0].character.name
    victim = npc_states[1].character.name

    # populate victim stored spesa
    game.person_spesa.setdefault(victim, []).append(("Uova", 2))

    # force discovery randomness deterministic (not required but reduce flakiness)
    real_random = random.random
    random.random = lambda: 0.99
    try:
        ok = game.npc_attempt_steal(thief)
    finally:
        random.random = real_random

    assert ok is True
    assert thief in game.person_spesa and len(game.person_spesa[thief]) >= 1

import os
import sys

print("TEST SCRIPT START")
# Ensure project root on sys.path so `from main import Game` works when running as a script
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from typing import TYPE_CHECKING, Any, cast

if TYPE_CHECKING:
    pass

print("about to create Game")

from main import Game as ConcreteGame

g = ConcreteGame(3)
print("created Game")
print("roommates", [r.name for r in g.roommates])
owner = g.roommates[0].name if g.roommates else "Player"
g.person_wallets[owner] = 100.0

ns = getattr(g, "npc_system", None)
ns_states = ns.npc_states if ns else []
if not ns_states:
    print("no npc_states")
    sys.exit(0)

npc = ns_states[0]
npc.current_action = "order_spesa"
if ns:
    intents = ns.update(cast(Any, g), 0.1)
else:
    intents = []
print("npc intents:", intents)

pending = getattr(g, "pending_deliveries", [])
print("pending count", len(pending))
if pending:
    d = pending[-1]
    print(
        "pending owner", d.owner, "is_spesa", d.is_spesa, "eta", d.eta_real, "items", d.spesa_items
    )
    # Fast-forward time to after ETA and run delivery update to trigger arrival
    g.real_elapsed += float(d.eta_real) + 0.1
    intents_after = g.delivery_system.update(cast(Any, g), 0.1)
    print("delivery intents after time travel:", intents_after)
    # Apply intents through intent router to mutate NPC state
    try:
        for it in intents_after:
            if hasattr(g, "intent_router"):
                g.intent_router.apply(it)
    except Exception as e:
        print("intent apply error", e)

    # Inspect NPC needs changes
    try:
        if ns:
            npc_state = next((n for n in ns.npc_states if n.character.name == d.owner), None)
        if npc_state:
            print(
                "npc meals_today",
                npc_state.needs.meals_today,
                "frustrazione",
                npc_state.needs.frustrazione,
            )
    except Exception as e:
        print("inspect error", e)

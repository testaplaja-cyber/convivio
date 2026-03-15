from main import Game
from models.intents import IntentType


def dump(ns, label):
    print(label)
    for i, n in enumerate(ns.npc_states[:10]):
        print(
            f"NPC[{i}] name={n.character.name} move_timer={n.move_timer:.3f} is_moving={n.is_moving} target=({n.target_x:.1f},{n.target_y:.1f}) current_action={n.current_action}"
        )


G = Game()
ns = getattr(G, "npc_system", None)
print("NPC count", len(ns.npc_states) if ns else 0)
dump(ns, "BEFORE")
# Force first NPC to attempt movement on next update (diagnostic)
if ns and ns.npc_states:
    ns.npc_states[0].move_timer = -1.0
    print("forced move_timer for", ns.npc_states[0].character.name)
intents = G.run_with_intents(frames=1)
print("intents_after_1", len(intents))
print("sample intents types:", [i.intent_type for i in intents[:20]])
dump(ns, "AFTER1")

intents2 = G.run_with_intents(frames=59)
print("intents_after_60", len(intents) + len(intents2))
print(
    "NPC_MOVE intents:",
    [i for i in intents + intents2 if i.intent_type == IntentType.NPC_MOVE][:10],
)
dump(ns, "AFTER60")

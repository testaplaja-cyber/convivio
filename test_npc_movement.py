from main import Game
from models.intents import IntentType

G = Game()
ns = G.npc_system
print("NPC count:", len(ns.npc_states))
for i, n in enumerate(ns.npc_states):
    print(f"NPC[{i}] {n.character.name} move_timer={n.move_timer:.2f}")

print("\nRunning 3 frames...")
intents = G.run_with_intents(frames=3)
print(f"Total intents: {len(intents)}")

npc_move_intents = [i for i in intents if i.intent_type == IntentType.NPC_MOVE]
print(f"NPC_MOVE intents: {len(npc_move_intents)}")
if npc_move_intents:
    print("Sample:", npc_move_intents[0].payload)

for i, n in enumerate(ns.npc_states):
    print(f"NPC[{i}] {n.character.name} move_timer={n.move_timer:.2f} is_moving={n.is_moving}")

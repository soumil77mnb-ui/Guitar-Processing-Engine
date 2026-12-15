import json
from config import DATA_DRY, DATA_SYNTH
from audio_io import load
from fingerprint import fingerprint
from loop import reflection_loop
from refine import local_search
from logger import save_run

clean = load(DATA_DRY / "audio.mp3")

name = "target_00"
target_fp = fingerprint(load(DATA_SYNTH / (name + ".wav")))
answers = json.loads((DATA_SYNTH / "answers.json").read_text())

# Phase 1: the agent finds the right area (few LLM calls)
print("Phase 1: agent")
agent_result = reflection_loop(clean, target_fp, rounds=4)
agent_best = agent_result[0]
history = agent_result[1]

# Phase 2: local search polishes the details (no LLM calls)
print()
print("Phase 2: local search from the agent's best")
refine_result = local_search(clean, target_fp, agent_best["knobs"], agent_best["score"], tries=80, seed=1)
final_knobs = refine_result[0]
final_score = refine_result[1]

final = {"round": "refine", "knobs": final_knobs, "score": final_score}
save_run(name, "hybrid", final, history)

print()
print("Agent only:", round(agent_best["score"], 2))
print("Hybrid:    ", round(final_score, 2))
print("Found:  ", final_knobs)
print("Correct:", answers[name])
print("Baseline: 1.14 after 200 tries")
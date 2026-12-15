import json
from config import DATA_DRY, DATA_SYNTH
from audio_io import load
from fingerprint import fingerprint
from loop import reflection_loop
from logger import save_run

clean = load(DATA_DRY / "audio.mp3")

name = "target_00"
target_fp = fingerprint(load(DATA_SYNTH / (name + ".wav")))
answers = json.loads((DATA_SYNTH / "answers.json").read_text())

result = reflection_loop(clean, target_fp, rounds=10)
best = result[0]
history = result[1]
save_run(name, "agent", best, history)

print()
print("Best score:", round(best["score"], 2), "in round", best["round"])
print("Found:  ", best["knobs"])
print("Correct:", answers[name])
print("Baseline: 1.14 after 200 tries")
from config import DATA_DRY, RUNS
from audio_io import load, save
from effects import render, standard

clean = load(DATA_DRY / "audio.mp3")

# 1. Standard order with crunch settings
crunch = standard({"drive": {"drive_db": 20}, "eq": {"mid_db": 4}})
save(render(clean, crunch), RUNS / "crunch_standard.wav")

# 2. Same pedals, but reverb placed BEFORE the drive
reordered = [
    {"type": "comp"},
    {"type": "reverb", "knobs": {"mix": 0.3}},
    {"type": "drive", "knobs": {"drive_db": 20}},
    {"type": "eq", "knobs": {"mid_db": 4}},
    {"type": "cab"},
]
save(render(clean, reordered), RUNS / "reverb_into_drive.wav")

print("Saved both. Compare them.")
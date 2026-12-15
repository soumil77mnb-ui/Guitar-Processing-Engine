import json
from config import DATA_DRY, DATA_SYNTH, RUNS
from audio_io import load, save
from effects import render, standard
from refine import copy_knobs

clean = load(DATA_DRY / "audio.mp3")
answers = json.loads((DATA_SYNTH / "answers.json").read_text())
correct = answers["target_00"]

# 1. The exact target
save(render(clean, standard(correct)), RUNS / "listen_1_target.wav")

# 2. Same, but bass moved from -11.4 to 0
no_bass_cut = copy_knobs(correct)
no_bass_cut["eq"]["bass_db"] = 0
save(render(clean, standard(no_bass_cut)), RUNS / "listen_2_bass_0.wav")

# 3. Same, but reverb removed
no_reverb = copy_knobs(correct)
no_reverb["reverb"]["mix"] = 0
save(render(clean, standard(no_reverb)), RUNS / "listen_3_reverb_0.wav")

print("Saved 3 files in runs/. Listen with headphones.")
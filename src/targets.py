import json
import random
from config import DATA_DRY, DATA_SYNTH
from audio_io import load, save
from effects import render, standard, PEDALS

# The knobs the search has to find: [pedal, knob]
SEARCH_KNOBS = [
    ["drive", "drive_db"],
    ["eq", "bass_db"],
    ["eq", "mid_db"],
    ["eq", "treble_db"],
    ["cab", "cutoff_hz"],
    ["reverb", "mix"],
]


def random_knobs(rng):
    # Pick a random value inside the allowed range for every search knob
    knobs = {}

    for item in SEARCH_KNOBS:
        pedal = item[0]
        knob = item[1]

        minimum = PEDALS[pedal][knob][0]
        maximum = PEDALS[pedal][knob][1]
        value = round(rng.uniform(minimum, maximum), 2)

        if pedal not in knobs:
            knobs[pedal] = {}
        knobs[pedal][knob] = value

    return knobs


def make_targets(count=10, seed=42):
    # Same seed = the same targets every time, so tests are repeatable
    rng = random.Random(seed)
    clean = load(DATA_DRY / "audio.mp3")
    answers = {}

    for i in range(count):
        knobs = random_knobs(rng)
        name = "target_" + str(i).zfill(2)     # target_00, target_01, ...

        audio = render(clean, standard(knobs))
        save(audio, DATA_SYNTH / (name + ".wav"))
        answers[name] = knobs

    # Save the correct knobs, like an answer key for an exam
    text = json.dumps(answers, indent=2)
    answers_file = DATA_SYNTH / "answers.json"
    answers_file.write_text(text)

    print("Saved", count, "targets and answers.json")


if __name__ == "__main__":
    make_targets()
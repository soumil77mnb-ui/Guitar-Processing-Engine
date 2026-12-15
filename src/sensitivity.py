import json
from config import DATA_DRY, DATA_SYNTH
from audio_io import load
from fingerprint import fingerprint
from distance import distance
from effects import render, standard, PEDALS
from targets import SEARCH_KNOBS
from refine import copy_knobs

# How many values to test across each knob's range
STEPS = 7


def sweep_values(minimum, maximum):
    # Evenly spaced values from minimum to maximum
    values = []
    for i in range(STEPS):
        value = minimum + (maximum - minimum) * i / (STEPS - 1)
        values.append(round(value, 2))
    return values


def main():
    clean = load(DATA_DRY / "audio.mp3")

    name = "target_00"
    target_fp = fingerprint(load(DATA_SYNTH / (name + ".wav")))
    answers = json.loads((DATA_SYNTH / "answers.json").read_text())
    correct = answers[name]

    print("Each knob is swept across its full range, all other knobs stay correct.")
    print("A high max score means the score can 'see' this knob.\n")

    for item in SEARCH_KNOBS:
        pedal = item[0]
        knob = item[1]
        minimum = PEDALS[pedal][knob][0]
        maximum = PEDALS[pedal][knob][1]

        scores = []
        for value in sweep_values(minimum, maximum):
            knobs = copy_knobs(correct)
            knobs[pedal][knob] = value
            audio = render(clean, standard(knobs))
            score = distance(audio, target_fp)[0]
            scores.append(round(float(score), 2))

        highest = max(scores)
        bar = "#" * int(highest * 2)
        print(pedal + "." + knob)
        print("   scores across range:", scores)
        print("   max score:", highest, bar)
        print()


if __name__ == "__main__":
    main()
import random
from effects import render, standard, PEDALS
from distance import distance
from targets import SEARCH_KNOBS

# How far each knob may move in one small step
STEP_SIZES = {
    "drive_db": 3,
    "bass_db": 3,
    "mid_db": 3,
    "treble_db": 3,
    "cutoff_hz": 800,
    "mix": 0.05,
}


def copy_knobs(knobs):
    # Make a separate copy so changing the new one does not change the old one
    new_knobs = {}
    for pedal in knobs:
        new_knobs[pedal] = {}
        for knob in knobs[pedal]:
            new_knobs[pedal][knob] = knobs[pedal][knob]
    return new_knobs


def nudge(knobs, rng):
    # Move every search knob a small random amount, staying inside its range
    new_knobs = copy_knobs(knobs)

    for item in SEARCH_KNOBS:
        pedal = item[0]
        knob = item[1]
        minimum = PEDALS[pedal][knob][0]
        maximum = PEDALS[pedal][knob][1]
        default = PEDALS[pedal][knob][2]

        if pedal not in new_knobs:
            new_knobs[pedal] = {}
        if knob in new_knobs[pedal]:
            value = new_knobs[pedal][knob]
        else:
            value = default

        step = STEP_SIZES[knob]
        value = value + rng.uniform(-step, step)

        if value < minimum:
            value = minimum
        if value > maximum:
            value = maximum

        new_knobs[pedal][knob] = round(value, 2)

    return new_knobs


def local_search(clean, target_fp, start_knobs, start_score, tries, seed):
    # Start from a good point and only keep small changes that improve the score
    rng = random.Random(seed)

    best_knobs = start_knobs
    best_score = start_score
    misses = 0

    for i in range(tries):
        candidate = nudge(best_knobs, rng)
        audio = render(clean, standard(candidate))
        score = distance(audio, target_fp)[0]

        if score < best_score:
            best_knobs = candidate
            best_score = float(score)
            misses = 0
            print("refine try", i, ": new best =", round(best_score, 2))
        else:
            misses = misses + 1

        # Stop if 25 tries in a row gave no improvement
        if misses >= 25:
            print("No improvement for 25 tries, stopping refine")
            break

    return best_knobs, best_score
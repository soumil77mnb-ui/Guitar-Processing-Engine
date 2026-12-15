import json
import random
from config import DATA_DRY, DATA_SYNTH
from audio_io import load
from effects import render, standard
from fingerprint import fingerprint
from distance import distance
from targets import random_knobs


def random_search(clean, target_fp, tries, seed):
    # Try random knob settings and keep the one with the lowest score.
    # This is the baseline the agent has to beat.
    rng = random.Random(seed)

    best_score = None
    best_knobs = None

    for i in range(tries):
        knobs = random_knobs(rng)
        audio = render(clean, standard(knobs))
        result = distance(audio, target_fp)
        score = result[0]

        if best_score is None or score < best_score:
            best_score = score
            best_knobs = knobs
            print("try", i, ": new best =", round(score, 2))

    return best_knobs, best_score


def main():
    clean = load(DATA_DRY / "audio.mp3")

    answers_file = DATA_SYNTH / "answers.json"
    answers = json.loads(answers_file.read_text())

    name = "target_00"
    target_audio = load(DATA_SYNTH / (name + ".wav"))
    target_fp = fingerprint(target_audio)

    result = random_search(clean, target_fp, tries=200, seed=1)
    best_knobs = result[0]
    best_score = result[1]

    print("Best score:", round(best_score, 2))
    print("Found:  ", best_knobs)
    print("Correct:", answers[name])


if __name__ == "__main__":
    main()
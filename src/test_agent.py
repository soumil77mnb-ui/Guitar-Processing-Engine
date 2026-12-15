import json
from config import DATA_DRY, DATA_SYNTH
from audio_io import load
from effects import render, standard
from fingerprint import fingerprint
from distance import distance
from agent import propose_knobs

clean = load(DATA_DRY / "audio.mp3")
clean_fp = fingerprint(clean)

name = "target_00"
target_fp = fingerprint(load(DATA_SYNTH / (name + ".wav")))
answers = json.loads((DATA_SYNTH / "answers.json").read_text())

result = propose_knobs(clean_fp, target_fp)
knobs = result[0]
reply = result[1]

if knobs == None:
    print("Couldn't find LLM Reply: ")
    print(reply)
else:
    audio = render(clean, standard(knobs))
    score = distance(audio, target_fp)[0]

    print("LLM guess: ", knobs)
    print("Correct: ", answers[name])
    print("Score: ", round(score, 2), "(baseline best after 200 tries was 1.14)")
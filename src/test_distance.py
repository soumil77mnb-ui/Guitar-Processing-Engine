from config import DATA_DRY
from audio_io import load
from effects import render, standard
from fingerprint import fingerprint
from distance import distance

clean = load(DATA_DRY / "audio.mp3")

# Target with known settings: drive 25, mids cut by 6 dB
target = render(clean, standard({"drive": {"drive_db": 25}, "eq": {"mid_db": -6}}))
target_fp = fingerprint(target)

# Change only the drive. The score should be lowest at 25 (a "V" shape).
drive_values = [0, 10, 20, 25, 30, 40]

for drive in drive_values:
    settings = {"drive": {"drive_db": drive}, "eq": {"mid_db": -6}}
    audio = render(clean, standard(settings))

    result = distance(audio, target_fp)
    total = result[0]
    parts = result[1]

    line = "drive=" + str(drive) + "  score=" + str(round(total, 2))
    for name in parts:
        line = line + "  " + name + "=" + str(round(parts[name], 2))
    print(line)
import matplotlib.pyplot as plt
from config import DATA_DRY
from audio_io import load
from effects import render, standard
from fingerprint import fingerprint

clean = load(DATA_DRY / "audio.mp3")

crunch = render(clean, standard({"drive": {"drive_db": 18}}))
metal = render(clean, standard({"drive": {"drive_db": 35}, "eq": {"mid_db": -8}}))

names = ["clean", "crunch", "metal"]
sounds = [clean, crunch, metal]

for i in range(len(names)):
    name = names[i]
    fp = fingerprint(sounds[i])

    print(name)
    print("  brightness:", round(fp["brightness"]))
    print("  noisiness: ", round(fp["noisiness"], 4))
    print("  squash:    ", round(fp["squash"], 2))

    plt.plot(fp["curve"], label=name)

plt.xlabel("Band (low to high frequency)")
plt.ylabel("Relative level (dB)")
plt.legend()
plt.show()
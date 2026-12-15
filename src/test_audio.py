from config import DATA_DRY, RUNS, SAMPLE_RATE
from audio_io import load, save

audio = load(DATA_DRY / "audio.mp3")

seconds = len(audio) / SAMPLE_RATE
loudest = abs(audio).max()

print("Samples:", len(audio))
print("Seconds:", round(seconds, 2))
print("Loudest point:", round(loudest, 2))

save(audio, RUNS / "clean_check.wav")
print("Saved runs/clean_check.wav")
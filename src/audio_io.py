import numpy as np
import librosa
import soundfile as sf
from config import SAMPLE_RATE


def load(path):
    # Read the file as mono audio at our standard sample rate
    result = librosa.load(path, sr=SAMPLE_RATE, mono=True)
    audio = result[0]

    # Remove silence at the start and the end
    trimmed = librosa.effects.trim(audio, top_db=40)
    audio = trimmed[0]

    audio = normalize(audio)
    return audio


def normalize(audio, peak=0.9):
    # Scale the audio so its loudest point is exactly `peak`
    loudest = np.max(np.abs(audio))
    audio = audio / loudest * peak
    return audio


def save(audio, path):
    sf.write(path, audio, SAMPLE_RATE)
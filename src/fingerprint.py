import numpy as np
import librosa
from config import SAMPLE_RATE

# Number of frequency bands, spaced the way human hearing works (mel scale)
N_BANDS = 24


def spectrum_curve(audio):
    # Energy in each band for every short time frame (rows = bands, columns = frames)
    mel = librosa.feature.melspectrogram(y=audio, sr=SAMPLE_RATE, n_mels=N_BANDS)

    # Average each band over the whole clip (axis=1 means "across the columns")
    average = mel.mean(axis=1)

    # Convert to decibels, which matches how we hear loudness
    db = librosa.power_to_db(average)

    # Subtract the overall level so only the SHAPE of the tone remains
    curve = db - db.mean()
    return curve


def fingerprint(audio):
    curve = spectrum_curve(audio)

    # Brightness: the "centre of mass" of the spectrum, in Hz
    centroid_per_frame = librosa.feature.spectral_centroid(y=audio, sr=SAMPLE_RATE)
    brightness = centroid_per_frame.mean()

    # Noisiness: 0 = pure tone, 1 = white noise
    flatness_per_frame = librosa.feature.spectral_flatness(y=audio)
    noisiness = flatness_per_frame.mean()

    # Squash: loudest point divided by average loudness.
    # Lower means more compressed or distorted.
    rms = np.sqrt(np.mean(audio ** 2))
    peak = np.max(np.abs(audio))
    squash = peak / rms

    result = {
        "curve": curve,
        "brightness": float(brightness),
        "noisiness": float(noisiness),
        "squash": float(squash),
    }
    return result
import numpy as np
from fingerprint import fingerprint

# How much each part matters in the final score
WEIGHTS = {
    "curve": 1.0,
    "brightness": 0.5,
    "noisiness": 0.5,
    "squash": 0.5,
}


def curve_difference(curve_a, curve_b):
    # Average difference between two curves, in dB (0 = identical shape)
    difference = curve_a - curve_b
    squared = difference ** 2
    average = np.mean(squared)
    return np.sqrt(average)


def relative_difference(value_a, value_b):
    # Compare two numbers by their ratio, so big and small units are treated fairly.
    # Twice as big and half as big count as the same difference.
    ratio = (value_a + 1e-9) / (value_b + 1e-9)
    difference = abs(np.log(ratio)) * 5

    # Cap at 10 so one feature can never dominate the score
    if difference > 10:
        difference = 10
    return difference


def compare(fp_a, fp_b):
    parts = {}
    parts["curve"] = curve_difference(fp_a["curve"], fp_b["curve"])
    parts["brightness"] = relative_difference(fp_a["brightness"], fp_b["brightness"])
    parts["noisiness"] = relative_difference(fp_a["noisiness"], fp_b["noisiness"])
    parts["squash"] = relative_difference(fp_a["squash"], fp_b["squash"])

    total = 0
    for name in parts:
        total = total + WEIGHTS[name] * parts[name]

    # total is the single score (lower = closer); parts shows where the difference comes from
    return total, parts


def distance(audio, target_fp):
    audio_fp = fingerprint(audio)
    return compare(audio_fp, target_fp)
import time
from effects import render, standard
from fingerprint import fingerprint
from distance import compare
from agent import summarize, propose_next_knobs

# Start from neutral settings, so round 1 gives the LLM something to compare against
START_KNOBS = {
    "drive": {"drive_db": 10},
    "eq": {"bass_db": 0, "mid_db": 0, "treble_db": 0},
    "cab": {"cutoff_hz": 6000},
    "reverb": {"mix": 0.1},
}

# Only show the LLM the last few rounds, so the prompt stays short
MEMORY = 5


def try_knobs(clean, knobs, target_fp, round_number):
    # Render one attempt and measure how close it is to the target
    audio = render(clean, standard(knobs))
    fp = fingerprint(audio)
    result = compare(fp, target_fp)
    score = result[0]
    parts = result[1]

    rounded_parts = {}
    for name in parts:
        rounded_parts[name] = round(float(parts[name]), 2)

    entry = {
        "round": round_number,
        "knobs": knobs,
        "summary": summarize(fp),
        "score": float(score),
        "parts": rounded_parts,
    }
    return entry


def reflection_loop(clean, target_fp, rounds=10, pause_seconds=2, hint=""):
    history = []
    rounds_without_improvement = 0

    # Round 0: the neutral starting point
    first = try_knobs(clean, START_KNOBS, target_fp, 0)
    history.append(first)
    best = first
    print("round 0: score =", round(first["score"], 2), "(starting point)")

    for round_number in range(1, rounds + 1):
        # Only the most recent rounds go into the prompt
        if len(history) > MEMORY:
            recent = history[len(history) - MEMORY:]
        else:
            recent = history

        result = propose_next_knobs(target_fp, recent, best, hint)
        knobs = result[0]

        if knobs is None or len(knobs) == 0:
            print("round", round_number, ": could not read the LLM reply, skipping")
            continue

        entry = try_knobs(clean, knobs, target_fp, round_number)
        history.append(entry)

        if entry["score"] < best["score"]:
            best = entry
            rounds_without_improvement = 0
            print("round", round_number, ": score =", round(entry["score"], 2), "(new best)")
        else:
            rounds_without_improvement = rounds_without_improvement + 1
            print("round", round_number, ": score =", round(entry["score"], 2))

        # Stop early if the agent is stuck, but always give it at least 5 rounds
        if rounds_without_improvement >= 3 and round_number >= 5:
            print("No improvement for 3 rounds, stopping early")
            break

        # Small pause so the free API rate limit is not hit
        time.sleep(pause_seconds)

    return best, history
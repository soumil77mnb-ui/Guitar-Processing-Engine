import json
from config import ROOT, DATA_DRY, DATA_REF
from audio_io import load, save
from fingerprint import fingerprint
from distance import distance
from effects import render, standard
from loop import reflection_loop
from refine import local_search

DEMO = ROOT / "demo"

REFERENCE_FILE = DATA_REF / "patch.wav"
CLEAN_FILE = DATA_DRY / "audio.mp3"

# Optional: describe the reference tone in a few words.
# Leave it empty ("") to rely on the measurements only.
TONE_HINT = "crunchy, driven rhythm tone"


def main():
    # 1. Load both inputs and save copies in the demo folder for listeners
    reference = load(REFERENCE_FILE)
    clean = load(CLEAN_FILE)
    save(reference, DEMO / "1_reference_tone.wav")
    save(clean, DEMO / "2_clean_input.wav")

    # 2. Describe the reference tone as numbers
    target_fp = fingerprint(reference)

    # 3. The agent picks the general direction (uses the hint if given)
    print("Phase 1: agent")
    agent_result = reflection_loop(clean, target_fp, rounds=6, hint=TONE_HINT)
    agent_best = agent_result[0]

    # 4. Local search polishes the details (no LLM calls)
    print()
    print("Phase 2: local search from the agent's best")
    result = local_search(clean, target_fp, agent_best["knobs"], agent_best["score"], tries=200, seed=1)
    found_knobs = result[0]
    found_score = result[1]

    # 5. Render the final tone and save the result
    output = render(clean, standard(found_knobs))
    save(output, DEMO / "3_matched_output.wav")

    final_parts = distance(output, target_fp)[1]
    rounded_parts = {}
    for name in final_parts:
        rounded_parts[name] = round(float(final_parts[name]), 2)

    report = {
        "reference": REFERENCE_FILE.name,
        "tone_hint": TONE_HINT,
        "agent_score": round(float(agent_best["score"]), 2),
        "final_score": round(float(found_score), 2),
        "score_breakdown": rounded_parts,
        "agent_knobs": agent_best["knobs"],
        "found_knobs": found_knobs,
    }
    (DEMO / "knobs.json").write_text(json.dumps(report, indent=2))

    print()
    print("Agent score:", round(float(agent_best["score"]), 2))
    print("Final score:", round(float(found_score), 2))
    print("Breakdown:  ", rounded_parts)
    print("Agent knobs:", agent_best["knobs"])
    print("Final knobs:", found_knobs)
    print("Listen in the demo folder: 1 (target), 2 (clean), 3 (matched).")


if __name__ == "__main__":
    main()
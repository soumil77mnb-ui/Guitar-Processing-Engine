import json
from effects import PEDALS
from targets import SEARCH_KNOBS
from llm import ask_llm


def summarize(fp):
    # Turn a fingerprint into a few readable numbers for the LLM.
    # The 24-band curve is shortened to 3 averages: low, mid and high.
    curve = fp["curve"]

    low_total = 0
    for i in range(0, 8):
        low_total = low_total + curve[i]

    mid_total = 0
    for i in range(8, 16):
        mid_total = mid_total + curve[i]

    high_total = 0
    for i in range(16, 24):
        high_total = high_total + curve[i]

    summary = {
        "low_db": round(float(low_total / 8), 1),
        "mid_db": round(float(mid_total / 8), 1),
        "high_db": round(float(high_total / 8), 1),
        "brightness_hz": round(fp["brightness"]),
        "fuzz": round(fp["noisiness"] * 100000, 1),   # scaled so the LLM can see small differences
        "squash": round(fp["squash"], 2),
    }
    return summary


def knob_ranges_text():
    # One line per knob, e.g. "drive.drive_db: 0 to 40"
    lines = []
    for item in SEARCH_KNOBS:
        pedal = item[0]
        knob = item[1]
        minimum = PEDALS[pedal][knob][0]
        maximum = PEDALS[pedal][knob][1]
        lines.append(pedal + "." + knob + ": " + str(minimum) + " to " + str(maximum))
    return "\n".join(lines)


def build_prompt(clean_summary, target_summary):
    # First guess, with no feedback yet
    prompt = (
        "You are an expert guitar tone engineer.\n"
        "A clean guitar goes through this chain: compressor, drive, EQ, cabinet, reverb.\n"
        "Choose knob values so the output sounds like the TARGET.\n\n"
        "Clean guitar measurements:\n" + json.dumps(clean_summary) + "\n\n"
        "Target measurements:\n" + json.dumps(target_summary) + "\n\n"
        "How to read them: low/mid/high_db are relative levels of each frequency region. "
        "Higher brightness = brighter. Higher fuzz = more distortion. "
        "Lower squash = more compressed or distorted.\n\n"
        "Allowed knobs and ranges:\n" + knob_ranges_text() + "\n\n"
        "Reply with ONLY valid JSON, no explanation, in exactly this shape:\n"
        '{"drive": {"drive_db": 0}, "eq": {"bass_db": 0, "mid_db": 0, "treble_db": 0}, '
        '"cab": {"cutoff_hz": 6000}, "reverb": {"mix": 0.1}}'
    )
    return prompt


def parse_knobs(text):
    # The LLM may wrap JSON in extra text or ``` fences.
    # Take everything from the first "{" to the last "}".
    start = text.find("{")
    end = text.rfind("}")
    if start == -1 or end == -1:
        return None

    json_text = text[start:end + 1]
    try:
        data = json.loads(json_text)
    except json.JSONDecodeError:
        return None

    # Keep only the knobs we search over, and only if they are numbers
    knobs = {}
    for item in SEARCH_KNOBS:
        pedal = item[0]
        knob = item[1]

        if pedal in data and knob in data[pedal]:
            value = data[pedal][knob]
            if isinstance(value, (int, float)):
                if pedal not in knobs:
                    knobs[pedal] = {}
                knobs[pedal][knob] = value

    return knobs


def propose_knobs(clean_fp, target_fp):
    prompt = build_prompt(summarize(clean_fp), summarize(target_fp))
    reply = ask_llm(prompt)
    knobs = parse_knobs(reply)
    return knobs, reply


def build_feedback_prompt(target_summary, history, best, hint=""):
    # Show the LLM what it tried so far and how close each try was
    history_text = ""
    for entry in history:
        history_text = history_text + "Round " + str(entry["round"]) + ":\n"
        history_text = history_text + "  knobs: " + json.dumps(entry["knobs"]) + "\n"
        history_text = history_text + "  result measurements: " + json.dumps(entry["summary"]) + "\n"
        history_text = history_text + "  score: " + str(round(entry["score"], 2)) + "\n"
        history_text = history_text + "  score breakdown: " + json.dumps(entry["parts"]) + "\n\n"

    best_text = (
        "Round " + str(best["round"]) + ", score " + str(round(best["score"], 2)) + "\n"
        "  knobs: " + json.dumps(best["knobs"]) + "\n"
        "  result measurements: " + json.dumps(best["summary"]) + "\n"
    )

    # Optional description of the target tone from the user
    hint_text = ""
    if hint != "":
        hint_text = (
            "The user describes the target tone as: \"" + hint + "\".\n"
            "Trust this description over the numbers when they disagree, "
            "because the reference may play different notes than the clean guitar.\n\n"
        )

    prompt = (
        "You are an expert guitar tone engineer tuning knobs step by step.\n"
        "Chain: compressor, drive, EQ, cabinet, reverb.\n"
        "Goal: make the result measurements match the TARGET. Lower score = closer (0 is perfect).\n\n"
        + hint_text +
        "Target measurements:\n" + json.dumps(target_summary) + "\n\n"
        "Best attempt so far:\n" + best_text + "\n"
        "Recent attempts:\n" + history_text +
        "How each knob moves the measurements:\n"
        "- If result low_db is higher than target, lower eq.bass_db. If lower, raise it.\n"
        "- If result mid_db is higher than target, lower eq.mid_db. If lower, raise it.\n"
        "- If result high_db or brightness is higher than target, lower eq.treble_db or cab.cutoff_hz.\n"
        "- squash is the strongest sign of drive: if result squash is higher than target, "
        "raise drive.drive_db; if lower, reduce it.\n"
        "- fuzz is a second sign: if result fuzz is lower than target, raise drive.drive_db.\n\n"
        "Rules:\n"
        "- Start from the BEST attempt, not the latest one.\n"
        "- Change only the 1 or 2 knobs that fix the biggest remaining difference.\n"
        "- Make small changes: at most 5 dB for EQ and drive, 1000 Hz for cutoff, 0.1 for mix.\n\n"
        "Allowed knobs and ranges:\n" + knob_ranges_text() + "\n\n"
        "Reply with ONLY valid JSON, no explanation, in exactly this shape:\n"
        '{"drive": {"drive_db": 0}, "eq": {"bass_db": 0, "mid_db": 0, "treble_db": 0}, '
        '"cab": {"cutoff_hz": 6000}, "reverb": {"mix": 0.1}}'
    )
    return prompt


def propose_next_knobs(target_fp, history, best, hint=""):
    prompt = build_feedback_prompt(summarize(target_fp), history, best, hint)
    reply = ask_llm(prompt)
    knobs = parse_knobs(reply)
    return knobs, reply
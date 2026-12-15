import json
from effects import PEDALS
from targets import SEARCH_KNOBS
from llm import ask_llm

def summarize(fp):
    # Turn a fingerprint into a few readable numbers for the LLM.
    # The 24-band curve is shortened to 3 averages : low, mid and high.
    curve = fp["curve"]

    low_total = 0
    for i in range(0,8):
        low_total = low_total + curve[i]

    mid_total = 0
    for i in range(8,16):
        mid_total = mid_total + curve[i]

    high_total = 0
    for i in range(16,24):
        high_total = high_total + curve[i]

    summary = {
        "low_db": round(float(low_total/8),1),
        "mid_db": round(float(mid_total/8),1),
        "high_db": round(float(high_total/8),1),
        "brightness_hz": round(fp["brightness"]),
        "noisiness": round(fp["noisiness"],4),
        "squash": round(fp["squash"], 2),
    }

    return summary

def knob_ranges_text():
    # One line per knob
    lines = []
    for item in SEARCH_KNOBS:
        pedal = item[0]
        knob = item[1]
        minimum = PEDALS[pedal][knob][0]
        maximum = PEDALS[pedal][knob][1]
        lines.append(pedal + "." + knob + ": " + str(minimum) + " to " + str(maximum))
    return "\n".join(lines)

def build_prompt(clean_summary, target_summary):
    prompt = (
        "You are an expert guitar tone engineer.\n"
        "A clean guitar goes through this chain: compressor, drive, EQ, cabinet, reverb.\n"
        "Choose knob values so the output sounds like the TARGET.\n\n"
        "Clean guitar measurements:\n" + json.dumps(clean_summary) + "\n\n"
        "Target measurements:\n" + json.dumps(target_summary) + "\n\n"
        "How to read them: low/mid/high_db are relative levels of each frequency region. "
        "Higher brightness = brighter. Higher noisiness = more distortion fuzz. "
        "Lower squash = more compressed or distorted.\n\n"
        "Allowed knobs and ranges:\n" + knob_ranges_text() + "\n\n"
        "Reply with ONLY valid JSON, no explanation, in exactly this shape:\n"
        '{"drive": {"drive_db": 0}, "eq": {"bass_db": 0, "mid_db": 0, "treble_db": 0}, '
        '"cab": {"cutoff_hz": 6000}, "reverb": {"mix": 0.1}}'
    )
    return prompt

def parse_knobs(text):
    start = text.find("{")
    end = text.rfind("}")
    if start == -1 or end == -1:
        return None

    json_text = text[start:end + 1]
    try:
        data = json.loads(json_text)
    except json.JSONDecodeError:
        return None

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
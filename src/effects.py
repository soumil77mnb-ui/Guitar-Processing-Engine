from pedalboard import Pedalboard
from pedalboard import Compressor
from pedalboard import HighpassFilter
from pedalboard import LowpassFilter
from pedalboard import Distortion
from pedalboard import LowShelfFilter
from pedalboard import PeakFilter
from pedalboard import HighShelfFilter
from pedalboard import Chorus
from pedalboard import Phaser
from pedalboard import Delay
from pedalboard import Reverb
from pedalboard import Convolution

from config import SAMPLE_RATE, ROOT
from audio_io import normalize

# Optional real speaker cabinet recording. Used only if the file exists.
CAB_IR = ROOT / "data" / "cab_ir.wav"

# Every pedal and its knobs. Each knob is [minimum, maximum, default].
# Mix knobs are kept low so effects never drown out the guitar.
PEDALS = {
    "comp": {
        "threshold_db": [-40, 0, -20],
        "ratio": [1, 8, 3],
    },
    "tight": {
        "cutoff_hz": [40, 250, 80],
    },
    "drive": {
        "drive_db": [0, 40, 10],
    },
    "eq": {
        "bass_db": [-12, 12, 0],
        "mid_db": [-12, 12, 0],
        "treble_db": [-12, 12, 0],
    },
    "cab": {
        "cutoff_hz": [3000, 9000, 6000],
    },
    "chorus": {
        "mix": [0, 0.4, 0.2],
    },
    "phaser": {
        "mix": [0, 0.4, 0.2],
    },
    "delay": {
        "time_s": [0.1, 0.8, 0.35],
        "mix": [0, 0.35, 0.15],
    },
    "reverb": {
        "mix": [0, 0.35, 0.1],
    },
}

# The usual real-world order of pedals
STANDARD_CHAIN = ["comp", "tight", "drive", "eq", "cab", "reverb"]


def clamp(pedal_type, knobs):
    # Fill in missing knobs with defaults and keep every value inside its range
    result = {}
    pedal_knobs = PEDALS[pedal_type]

    for name in pedal_knobs:
        minimum = pedal_knobs[name][0]
        maximum = pedal_knobs[name][1]
        default = pedal_knobs[name][2]

        if name in knobs:
            value = knobs[name]
        else:
            value = default

        if value < minimum:
            value = minimum
        if value > maximum:
            value = maximum

        result[name] = value

    return result


def build(pedal_type, k):
    # Turn one pedal and its knob values into real pedalboard effects.
    # Returns a list, because some pedals (eq, cab) are made of several effects.
    effects = []

    if pedal_type == "comp":
        effects.append(Compressor(threshold_db=k["threshold_db"], ratio=k["ratio"]))

    elif pedal_type == "tight":
        effects.append(HighpassFilter(cutoff_frequency_hz=k["cutoff_hz"]))

    elif pedal_type == "drive":
        effects.append(Distortion(drive_db=k["drive_db"]))

    elif pedal_type == "eq":
        effects.append(LowShelfFilter(cutoff_frequency_hz=120, gain_db=k["bass_db"]))
        effects.append(PeakFilter(cutoff_frequency_hz=750, gain_db=k["mid_db"], q=0.8))
        effects.append(HighShelfFilter(cutoff_frequency_hz=3000, gain_db=k["treble_db"]))

    elif pedal_type == "cab":
        if CAB_IR.exists():
            effects.append(Convolution(str(CAB_IR)))
        else:
            effects.append(HighpassFilter(cutoff_frequency_hz=80))
            effects.append(LowpassFilter(cutoff_frequency_hz=k["cutoff_hz"]))

    elif pedal_type == "chorus":
        effects.append(Chorus(rate_hz=1.0, depth=0.25, mix=k["mix"]))

    elif pedal_type == "phaser":
        effects.append(Phaser(rate_hz=0.5, mix=k["mix"]))

    elif pedal_type == "delay":
        effects.append(Delay(delay_seconds=k["time_s"], feedback=0.3, mix=k["mix"]))

    elif pedal_type == "reverb":
        effects.append(Reverb(room_size=0.5, wet_level=k["mix"], dry_level=1.0))

    else:
        raise ValueError("Unknown pedal: " + pedal_type)

    return effects


def render(audio, chain):
    # chain is a list of pedals in signal order, for example:
    # [{"type": "drive", "knobs": {"drive_db": 25}}, {"type": "reverb"}]
    all_effects = []

    for pedal in chain:
        pedal_type = pedal["type"]

        if "knobs" in pedal:
            given_knobs = pedal["knobs"]
        else:
            given_knobs = {}

        knobs = clamp(pedal_type, given_knobs)
        pedal_effects = build(pedal_type, knobs)

        for effect in pedal_effects:
            all_effects.append(effect)

    board = Pedalboard(all_effects)
    output = board(audio, SAMPLE_RATE)
    output = normalize(output)
    return output


def standard(overrides=None):
    # Build the standard chain. `overrides` changes only the knobs you name, for example:
    # standard({"drive": {"drive_db": 30}, "eq": {"mid_db": -6}})
    if overrides is None:
        overrides = {}

    chain = []
    for pedal_type in STANDARD_CHAIN:
        if pedal_type in overrides:
            knobs = overrides[pedal_type]
        else:
            knobs = {}

        pedal = {"type": pedal_type, "knobs": knobs}
        chain.append(pedal)

    return chain
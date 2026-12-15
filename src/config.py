from pathlib import Path

# The project folder (one level above this src folder)
ROOT = Path(__file__).resolve().parent.parent

# Folders used across the project
DATA_DRY = ROOT / "data" / "dry"
DATA_REF = ROOT / "data" / "reference"
DATA_SYNTH = ROOT / "data" / "synthetic"
RUNS = ROOT / "runs"

# Every clip is converted to this sample rate so comparisons are fair
SAMPLE_RATE = 44100
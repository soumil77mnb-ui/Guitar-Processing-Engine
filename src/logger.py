import json
from datetime import datetime
from config import RUNS


def save_run(target_name, method, best, history):
    # Save one full run (every round) as a JSON file in the runs folder
    time_text = datetime.now().strftime("%Y%m%d_%H%M%S")
    file_name = target_name + "_" + method + "_" + time_text + ".json"

    data = {
        "target": target_name,
        "method": method,
        "best_score": best["score"],
        "best_round": best["round"],
        "best_knobs": best["knobs"],
        "rounds_used": len(history) - 1,   # round 0 is the starting point, not an LLM call
        "history": history,
    }

    path = RUNS / file_name
    path.write_text(json.dumps(data, indent=2))
    print("Saved log:", file_name)
    return path
import json
from config import DATA_DRY, DATA_SYNTH, RUNS
from audio_io import load
from fingerprint import fingerprint
from baseline import random_search
from loop import reflection_loop
from refine import local_search

# Start with a few targets to save API quota, then raise to 10
NUMBER_OF_TARGETS = 3


def evaluate_target(clean, name):
    target_fp = fingerprint(load(DATA_SYNTH / (name + ".wav")))
    result = {"target": name}

    print("\n===", name, "=== random 50")
    random_result = random_search(clean, target_fp, tries=50, seed=1)
    result["random_50"] = round(float(random_result[1]), 2)

    print("\n===", name, "=== random 200")
    random_result = random_search(clean, target_fp, tries=200, seed=1)
    result["random_200"] = round(float(random_result[1]), 2)

    print("\n===", name, "=== agent")
    agent_result = reflection_loop(clean, target_fp, rounds=8)
    agent_best = agent_result[0]
    agent_history = agent_result[1]
    result["agent"] = round(agent_best["score"], 2)
    result["llm_calls"] = len(agent_history) - 1

    # Hybrid reuses the agent's result, so it costs no extra LLM calls
    print("\n===", name, "=== hybrid (refining the agent's best)")
    refine_result = local_search(clean, target_fp, agent_best["knobs"], agent_best["score"], tries=80, seed=1)
    result["hybrid"] = round(float(refine_result[1]), 2)

    # Local search alone from the neutral start, with no LLM (checks if the agent adds value)
    from loop import START_KNOBS, try_knobs
    start = try_knobs(clean, START_KNOBS, target_fp, 0)
    print("\n===", name, "=== local search only (no LLM)")
    refine_only = local_search(clean, target_fp, START_KNOBS, start["score"], tries=80, seed=1)
    result["refine_only"] = round(float(refine_only[1]), 2)

    return result


def print_table(results):
    print("\n\nRESULTS (lower score = closer to target)")
    print("target       random_50  random_200  agent  hybrid  refine_only  llm_calls")

    totals = {"random_50": 0, "random_200": 0, "agent": 0, "hybrid": 0, "refine_only": 0}

    for row in results:
        line = row["target"].ljust(13)
        line = line + str(row["random_50"]).ljust(11)
        line = line + str(row["random_200"]).ljust(12)
        line = line + str(row["agent"]).ljust(7)
        line = line + str(row["hybrid"]).ljust(8)
        line = line + str(row["refine_only"]).ljust(13)
        line = line + str(row["llm_calls"])
        print(line)

        for method in totals:
            totals[method] = totals[method] + row[method]

    count = len(results)
    line = "AVERAGE".ljust(13)
    line = line + str(round(totals["random_50"] / count, 2)).ljust(11)
    line = line + str(round(totals["random_200"] / count, 2)).ljust(12)
    line = line + str(round(totals["agent"] / count, 2)).ljust(7)
    line = line + str(round(totals["hybrid"] / count, 2)).ljust(8)
    line = line + str(round(totals["refine_only"] / count, 2)).ljust(13)
    print(line)


def main():
    clean = load(DATA_DRY / "audio.mp3")
    results = []

    for i in range(NUMBER_OF_TARGETS):
        name = "target_" + str(i).zfill(2)
        row = evaluate_target(clean, name)
        results.append(row)

        # Save after every target, so nothing is lost if the run stops halfway
        (RUNS / "eval_results.json").write_text(json.dumps(results, indent=2))

    print_table(results)


if __name__ == "__main__":
    main()
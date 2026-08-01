"""
decide - a small decision-triage helper.

Idea: most decisions don't deserve deep research. This tool forces you to
classify a decision first (reversible? costly to get wrong?), then routes you
down a FAST path (hard constraints: option cap, time cap, satisficing rule)
or a DELIBERATE path (weighted criteria) accordingly. Every run is logged so
you can look back later and see whether your triage judgment was right.
"""

import json
import argparse
import time
from datetime import datetime
from pathlib import Path

from platformdirs import user_data_dir

APP_NAME = "satisfice"
DATA_DIR = Path(user_data_dir(APP_NAME))
LOG_PATH = DATA_DIR / "decision_log.json"


def load_log():
    if LOG_PATH.exists():
        try:
            return json.loads(LOG_PATH.read_text())
        except json.JSONDecodeError:
            return []
    return []


def save_log(entries):
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    LOG_PATH.write_text(json.dumps(entries, indent=2))


def ask(prompt, options=None):
    while True:
        raw = input(prompt).strip()
        if options is None:
            if raw:
                return raw
            print("  (please enter something)")
            continue
        if raw.lower() in options:
            return raw.lower()
        print(f"  (please answer one of: {', '.join(options)})")


def ask_int(prompt, low, high):
    while True:
        raw = input(prompt).strip()
        try:
            val = int(raw)
            if low <= val <= high:
                return val
        except ValueError:
            pass
        print(f"  (enter a whole number from {low} to {high})")


def triage():
    print("\n--- Triage ---")
    decision = ask("What's the decision? ")
    reversible = ask("Reversible / low-commitment if wrong? (y/n): ", ["y", "n"])
    stakes = ask("Cost of getting it wrong - low, medium, or high? ", ["low", "medium", "high"])

    if reversible == "y" and stakes in ("low", "medium"):
        path = "fast"
    else:
        path = "deliberate"

    print(f"\n-> Routing you down the {path.upper()} path.\n")
    return decision, path


def fast_path():
    print("--- Fast path: this is a two-way door, don't overthink it ---")
    print("Rules: max 3 options, set a satisficing bar, take the first one that clears it.\n")

    n = ask_int("How many options are you actually considering (1-3)? ", 1, 3)
    options = [ask(f"  Option {i + 1}: ") for i in range(n)]
    bar = ask("What's your 'good enough' bar (one line, be concrete)? ")

    print("\nGo through your options IN ORDER. Stop at the first one that clears the bar.")
    for opt in options:
        clears = ask(f"  Does '{opt}' clear the bar? (y/n): ", ["y", "n"])
        if clears == "y":
            print(f"\nDone. Go with: {opt}\n")
            return {"options": options, "bar": bar, "chosen": opt}

    print("\nNone cleared the bar as stated - either loosen the bar or add one more option.\n")
    return {"options": options, "bar": bar, "chosen": None}


def deliberate_path():
    print("--- Deliberate path: this one's worth real comparison ---")
    n = ask_int("How many options (2-5)? ", 2, 5)
    options = [ask(f"  Option {i + 1}: ") for i in range(n)]

    n_crit = ask_int("How many criteria matter (2-5)? ", 2, 5)
    criteria = []
    for i in range(n_crit):
        name = ask(f"  Criterion {i + 1} name: ")
        weight = ask_int(f"  Weight for '{name}' (1-5): ", 1, 5)
        criteria.append((name, weight))

    scores = {opt: 0 for opt in options}
    print("\nScore each option 1-5 on each criterion.")
    for opt in options:
        print(f" {opt}:")
        for name, weight in criteria:
            s = ask_int(f"   {name} (1-5): ", 1, 5)
            scores[opt] += s * weight

    ranked = sorted(scores.items(), key=lambda kv: kv[1], reverse=True)
    print("\nWeighted ranking:")
    for opt, total in ranked:
        print(f"  {opt}: {total}")
    print(f"\nTop option: {ranked[0][0]}\n")

    return {"options": options, "criteria": criteria, "scores": scores, "chosen": ranked[0][0]}


def new_decision():
    start = time.time()
    decision, path = triage()
    result = fast_path() if path == "fast" else deliberate_path()
    elapsed = round(time.time() - start, 1)

    entry = {
        "timestamp": datetime.now().isoformat(timespec="seconds"),
        "decision": decision,
        "path": path,
        "seconds_spent": elapsed,
        "result": result,
        "outcome": None,
    }
    log = load_log()
    log.append(entry)
    save_log(log)
    print(f"Logged. Took {elapsed}s. Run 'satisfice --review' later to note how it turned out.\n")


def list_decisions(log):
    if not log:
        print("No decisions logged yet.")
        return
    for i, e in enumerate(log):
        chosen = e["result"].get("chosen", "?")
        outcome = e.get("outcome") or "(no outcome noted)"
        print(f"[{i}] {e['timestamp']}  ({e['path']}, {e['seconds_spent']}s)")
        print(f"    decision: {e['decision']}")
        print(f"    chosen:   {chosen}")
        print(f"    outcome:  {outcome}\n")


def review():
    log = load_log()
    pending = [i for i, e in enumerate(log) if e.get("outcome") is None]
    if not pending:
        print("Nothing pending review.")
        list_decisions(log)
        return

    print(f"{len(pending)} decision(s) without an outcome noted.\n")
    for i in pending:
        e = log[i]
        chosen = e["result"].get("chosen", "?")
        print(f"Decision: {e['decision']}  (chosen: {chosen}, {e['path']} path)")
        note = input("  How'd it turn out? (blank to skip): ").strip()
        if note:
            e["outcome"] = note
    save_log(log)
    print("\nSaved.\n")


def main():
    parser = argparse.ArgumentParser(prog="satisfice", description="Decision triage helper")
    parser.add_argument("--review", action="store_true", help="review past decisions, add outcomes")
    parser.add_argument("--list", action="store_true", help="list past decisions")
    parser.add_argument("--where", action="store_true", help="print the log file location and exit")
    args = parser.parse_args()

    if args.where:
        print(LOG_PATH)
    elif args.review:
        review()
    elif args.list:
        list_decisions(load_log())
    else:
        new_decision()


if __name__ == "__main__":
    main()

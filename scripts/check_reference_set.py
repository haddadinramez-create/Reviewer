"""Check that Moderation Policy v1.0 reproduces every reference label (PROC-04).

Applies the PROC-02 decision order to the rule IDs mapped in
policy/reference_set.json and compares the result with reviewer_decision in
data/labelled_clips.csv. Exits non-zero on any mismatch or unknown rule ID.
"""
import csv
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def decide(rule_ids, exception, graphic_after_context, policy):
    rules, severity = policy["rules"], policy["severity"]
    # 1. Hard limits: any match removes, no exception applies.
    if any(rules[r]["hard_limit"] for r in rule_ids):
        return "remove"
    actions = []
    for r in rule_ids:
        action = rules[r]["action"]
        # 3. An exception only lowers rules that list it.
        if exception and exception in rules[r]["exceptions"]:
            effect = policy["exceptions"][exception]["effect"]
            lowered = effect["graphic" if graphic_after_context else "not_graphic"]
            if severity[lowered] < severity[action]:
                action = lowered
        actions.append(action)
    # 4. Most severe remaining action wins; 5. no match -> allow.
    return max(actions, key=severity.get, default="allow")


def main():
    policy = json.loads((ROOT / "policy/rules.json").read_text())
    ref = json.loads((ROOT / "policy/reference_set.json").read_text())["clips"]
    with open(ROOT / "data/labelled_clips.csv", newline="") as f:
        labels = {row["clip_id"]: row for row in csv.DictReader(f)}

    failures = 0
    for clip_id, row in labels.items():
        entry = ref.get(clip_id)
        if entry is None:
            print(f"FAIL {clip_id}: not mapped in reference_set.json")
            failures += 1
            continue
        unknown = [r for r in entry["rules"] if r not in policy["rules"]]
        if unknown or (entry["exception"] and entry["exception"] not in policy["exceptions"]):
            print(f"FAIL {clip_id}: unknown IDs {unknown or entry['exception']}")
            failures += 1
            continue
        got = decide(entry["rules"], entry["exception"],
                     entry.get("graphic_after_context", False), policy)
        want = row["reviewer_decision"]
        status = "ok  " if got == want else "FAIL"
        failures += got != want
        exc = f" + {entry['exception']}" if entry["exception"] else ""
        print(f"{status} {clip_id}: {', '.join(entry['rules'])}{exc} -> {got} (label: {want})")

    print(f"\n{len(labels) - failures}/{len(labels)} reference clips match policy v{policy['policy_version']}")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())

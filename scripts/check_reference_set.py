"""Check that the moderation policy reproduces every reference label (PROC-04).

Applies the PROC-02 decision order to the rule IDs mapped in
policy/reference_set.json and compares the result with reviewer_decision in
data/labelled_clips.csv. Exits non-zero on any mismatch, unknown ID, or a
clip that does not meet the conditions of the rule or exception it cites.
"""
import csv
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def check_conditions(entry, row, policy):
    """Return a list of reasons the mapping breaks a rule's own conditions."""
    problems = []
    rules = policy["rules"]
    for r in entry["rules"]:
        limit = rules[r].get("max_harm_seconds")
        if limit is not None:
            start, end = row["reviewer_harm_start_seconds"], row["reviewer_harm_end_seconds"]
            if not start or not end or float(end) - float(start) >= limit:
                problems.append(f"{r} needs a harm window under {limit}s (got {start}-{end})")
    exception = entry.get("exception")
    if exception:
        if any(rules[r]["hard_limit"] or rules[r]["remove_trigger"] for r in entry["rules"]):
            problems.append(f"{exception} cannot apply alongside a hard limit or remove trigger")
        required = policy["exceptions"][exception].get("requires", [])
        signs = entry.get("news_signs", {})
        missing = [s for s in required if not signs.get(s)]
        if missing:
            problems.append(f"{exception} missing required signs: {', '.join(missing)}")
        if exception == "NEWS-01" and row["is_news_report"] != "true":
            problems.append("NEWS-01 cited but is_news_report is not true")
    return problems


def decide(entry, policy):
    rules, severity = policy["rules"], policy["severity"]
    rule_ids, exception = entry["rules"], entry.get("exception")
    # 1. Hard limits and remove triggers: remove, no exception applies.
    if any(rules[r]["hard_limit"] or rules[r]["remove_trigger"] for r in rule_ids):
        return "remove"
    actions = []
    for r in rule_ids:
        action = rules[r]["action"]
        # 3. An exception only lowers rules that list it.
        if exception and exception in rules[r]["exceptions"]:
            effect = policy["exceptions"][exception]["effect"]
            graphic = entry.get("graphic_after_context", True)
            lowered = effect["graphic" if graphic else "not_graphic"]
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
    families = policy["families"]
    for rule_id in list(policy["rules"]) + list(policy["exceptions"]):
        family, _, number = rule_id.rpartition("-")
        if family not in families or not (len(number) == 2 and number.isdigit()):
            print(f"FAIL {rule_id}: not a <FAMILY>-<NN> ID in {', '.join(families)}")
            failures += 1

    for clip_id, row in labels.items():
        entry = ref.get(clip_id)
        if entry is None:
            print(f"FAIL {clip_id}: not mapped in reference_set.json")
            failures += 1
            continue
        unknown = [r for r in entry["rules"] if r not in policy["rules"]]
        exception = entry.get("exception")
        if unknown or (exception and exception not in policy["exceptions"]):
            print(f"FAIL {clip_id}: unknown IDs {unknown or exception}")
            failures += 1
            continue
        problems = check_conditions(entry, row, policy)
        got = decide(entry, policy)
        want = row["reviewer_decision"]
        ok = got == want and not problems
        failures += not ok
        exc = f" + {exception}" if exception else ""
        print(f"{'ok  ' if ok else 'FAIL'} {clip_id}: {', '.join(entry['rules'])}{exc} -> {got} (label: {want})")
        for p in problems:
            print(f"     {p}")

    print(f"\n{len(labels) - failures}/{len(labels)} reference clips match policy v{policy['policy_version']}")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())

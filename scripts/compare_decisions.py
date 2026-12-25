"""Compare the upload decisions with Lena Okafor's labels.

    python3 scripts/compare_decisions.py                    # decide all 12 clips, then report
    python3 scripts/compare_decisions.py CLIP-004 CLIP-010  # decide these again, then report

Clips come from data/labelled_clips.csv. A clip matches when the script's allow,
restrict or remove equals reviewer_decision. A clip in human review never
matches. The report covers every clip and goes to reports/clip_decisions.md.
"""
import argparse
import csv
import json
import sys

from decide_upload import DEFAULT_MODEL, LANGSMITH_PROJECT, ROOT, decide_clip, langsmith_client, read_env


def read_csv(name):
    with open(ROOT / "data" / name, newline="", encoding="utf-8") as f:
        return {row["clip_id"]: row for row in csv.DictReader(f)}


def build_report(labels, picks, records, project_link):
    rows, matches = [], 0
    for clip_id, label in labels.items():
        record = records[clip_id]
        match = record["decision"] == label["reviewer_decision"]
        matches += match
        rules = ", ".join(dict.fromkeys(f["rule_id"] for f in record["findings"])) or "none"
        rows.append(f"| {clip_id} | {record['decision'] or 'human_review'} | {label['reviewer_decision']} "
                    f"| {'yes' if match else 'no'} | {rules} | {picks[clip_id]['match']} |")
    waiting = [c for c in labels if records[c]["status"] == "human_review"]
    lines = [
        "# Clip decision report", "",
        f"**{matches} of {len(labels)} clips match** Lena Okafor's label.", "",
        f"- LangSmith project: {project_link}",
        f"- Model: {', '.join(sorted({records[c]['model'] for c in labels}))}",
        f"- Policy: v{', v'.join(sorted({records[c]['policy_version'] for c in labels}))}",
        f"- Decided: {min(records[c]['decided_at'] for c in labels)} to "
        f"{max(records[c]['decided_at'] for c in labels)}", "",
        "| Clip | Script decision | Lena's label | Match | Rules the script cited | Footage |",
        "|---|---|---|---|---|---|", *rows, "",
        "Lena labelled the original uploads. The script saw XD-Violence clips picked to resemble them, so a",
        "mismatch can come from different footage. **Footage** is how close each pick is to the original",
        "(`data/clip_picks.csv`).", ""]
    if waiting:
        lines += ["## In human review", ""]
        lines += [f"- {c}: {'; '.join(records[c]['review_reasons'])[:200]}" for c in waiting] + [""]
    return "\n".join(lines), matches


def main():
    labels, picks = read_csv("labelled_clips.csv"), read_csv("clip_picks.csv")
    parser = argparse.ArgumentParser(description="Compare upload decisions with the reviewer's labels.")
    parser.add_argument("clip_ids", nargs="*", metavar="CLIP-NNN", help="clips to decide (default: all)")
    parser.add_argument("--model", default=DEFAULT_MODEL)
    args = parser.parse_args()
    if unknown := set(args.clip_ids) - set(labels):
        parser.error(f"not in data/labelled_clips.csv: {', '.join(sorted(unknown))}")

    env = read_env()
    langsmith = langsmith_client(env)
    if langsmith is None:
        sys.exit("Tracing is off. Set LANGSMITH_API_KEY and LANGSMITH_TRACING=true in .env (docs/TRACING.md)")

    failed = [c for c in args.clip_ids or labels if decide_clip(c, args.model, env, langsmith)[1]]

    records = {}
    for clip_id in labels:
        path = ROOT / "decisions" / f"{clip_id}.json"
        if not path.is_file():
            sys.exit(f"No report written: {clip_id} has no decision yet")
        records[clip_id] = json.loads(path.read_text(encoding="utf-8"))
    project = langsmith.read_project(project_name=env.get("LANGSMITH_PROJECT") or LANGSMITH_PROJECT)
    report, matches = build_report(labels, picks, records, project.url)
    out = ROOT / "reports" / "clip_decisions.md"
    out.parent.mkdir(exist_ok=True)
    out.write_text(report, encoding="utf-8")
    print(f"{matches} of {len(labels)} match -> {out.relative_to(ROOT)}")
    if failed:
        print(f"Gemini gave no answer for {', '.join(failed)}. Run those again.")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())

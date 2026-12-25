"""Compare the upload decisions with Lena Okafor's labels.

    python3 scripts/compare_decisions.py                    # decide all 12 clips, then report
    python3 scripts/compare_decisions.py CLIP-004 CLIP-010  # decide these again, then report
    python3 scripts/compare_decisions.py --report-only      # report on the saved decisions

Clips come from data/labelled_clips.csv. A clip matches when the script's allow,
restrict or remove equals reviewer_decision. A clip in human review never
matches. A clip with no decision file is shown as no answer yet and left out of the
count. The report goes to reports/clip_decisions.md.

The likely reason for each mismatch, and the notes on news clips, are written by hand in data/clip_notes.csv.
A note is used only while the script's decision is still the one it explains.
"""
import argparse
import csv
import json
import sys

from decide_upload import DEFAULT_MODEL, LANGSMITH_PROJECT, ROOT, decide_clip, langsmith_client, read_env


def read_csv(name):
    with open(ROOT / "data" / name, newline="", encoding="utf-8") as f:
        return {row["clip_id"]: row for row in csv.DictReader(f)}


def wrong_clips(labels, notes, records, unanswered):
    lines = ["## Clips the script got wrong", ""]
    if unanswered:
        lines += [f"**Incomplete:** no answer yet from Gemini for {', '.join(unanswered)}.", ""]
    wrong = [c for c in labels if c in records and records[c]["decision"] != labels[c]["reviewer_decision"]]
    if not wrong:
        return lines + ["None.", ""]
    lines += ["| Clip | Script decision | Lena's label | Cause | Likely reason |", "|---|---|---|---|---|"]
    for c in wrong:
        decision = records[c]["decision"] or "human_review"
        note = notes.get(c, {})
        if note.get("script_decision") != decision:
            note = {"cause": "Not reviewed yet", "reason": "-"}
        lines.append(f"| {c} | {decision} | {labels[c]['reviewer_decision']} | {note['cause']} | {note['reason']} |")
    return lines + ["", "The reasons come from comparing the frames and transcript with Lena's notes. They are a reading of the",
                    "evidence, not something Gemini reported.", ""]


def news_clips(labels, notes, records):
    lines = ["## News clips", "", "The clips labelled as news reports (`is_news_report`), side by side.", "",
             "| Clip | Script decision | Lena's label | News exception cited | Note |", "|---|---|---|---|---|"]
    for c, label in labels.items():
        if label["is_news_report"] == "true":
            record = records.get(c)
            decision = (record["decision"] or "human_review") if record else "no answer yet"
            cited = ("yes" if "NEWS-01" in [f["rule_id"] for f in record["findings"]] else "no") if record else "-"
            note = notes.get(c, {})
            reason = note["reason"] if note.get("script_decision") == decision else "-"
            lines.append(f"| {c} | {decision} | {label['reviewer_decision']} | {cited} | {reason} |")
    return lines + [""]


def build_report(labels, picks, notes, records, project_link):
    rows, matches = [], 0
    for clip_id, label in labels.items():
        record = records.get(clip_id)
        if record is None:
            rows.append(f"| {clip_id} | no answer yet | {label['reviewer_decision']} | - | - "
                        f"| {picks[clip_id]['match']} |")
            continue
        match = record["decision"] == label["reviewer_decision"]
        matches += match
        rules = ", ".join(dict.fromkeys(f["rule_id"] for f in record["findings"])) or "none"
        rows.append(f"| {clip_id} | {record['decision'] or 'human_review'} | {label['reviewer_decision']} "
                    f"| {'yes' if match else 'no'} | {rules} | {picks[clip_id]['match']} |")
    done = [c for c in labels if c in records]
    unanswered = [c for c in labels if c not in records]
    waiting = [c for c in done if records[c]["status"] == "human_review"]
    count = f"**{matches} of {len(done)} clips match** Lena Okafor's label."
    if unanswered:
        count = (f"**Partial: {matches} of {len(done)} clips decided so far match** Lena Okafor's label. "
                 f"No answer yet from Gemini: {', '.join(unanswered)}.")
    lines = [
        "# Clip decision report", "",
        count, "",
        f"- LangSmith project: {project_link}",
        f"- Model: {', '.join(sorted({records[c]['model'] for c in done}))}",
        f"- Policy: v{', v'.join(sorted({records[c]['policy_version'] for c in done}))}",
        f"- Decided: {min(records[c]['decided_at'] for c in done)} to "
        f"{max(records[c]['decided_at'] for c in done)}", "",
        "| Clip | Script decision | Lena's label | Match | Rules the script cited | Footage |",
        "|---|---|---|---|---|---|", *rows, "",
        "Lena labelled the original uploads. The script saw XD-Violence clips picked to resemble them, so a",
        "mismatch can come from different footage. **Footage** is how close each pick is to the original",
        "(`data/clip_picks.csv`).", ""]
    lines += wrong_clips(labels, notes, records, unanswered) + news_clips(labels, notes, records)
    if waiting:
        lines += ["## In human review", ""]
        lines += [f"- {c}: {'; '.join(records[c]['review_reasons'])[:200]}" for c in waiting] + [""]
    return "\n".join(lines), matches


def main():
    labels, picks = read_csv("labelled_clips.csv"), read_csv("clip_picks.csv")
    notes = read_csv("clip_notes.csv")
    parser = argparse.ArgumentParser(description="Compare upload decisions with the reviewer's labels.")
    parser.add_argument("clip_ids", nargs="*", metavar="CLIP-NNN", help="clips to decide (default: all)")
    parser.add_argument("--model", default=DEFAULT_MODEL)
    parser.add_argument("--report-only", action="store_true", help="make no Gemini calls")
    args = parser.parse_args()
    if unknown := set(args.clip_ids) - set(labels):
        parser.error(f"not in data/labelled_clips.csv: {', '.join(sorted(unknown))}")

    env = read_env()
    langsmith = langsmith_client(env)
    if langsmith is None:
        sys.exit("Tracing is off. Set LANGSMITH_API_KEY and LANGSMITH_TRACING=true in .env (docs/TRACING.md)")

    to_run = [] if args.report_only else args.clip_ids or labels
    failed = [c for c in to_run if decide_clip(c, args.model, env, langsmith)[1]]

    records = {}
    for clip_id in labels:
        path = ROOT / "decisions" / f"{clip_id}.json"
        if path.is_file():
            records[clip_id] = json.loads(path.read_text(encoding="utf-8"))
    if not records:
        sys.exit("No report written: no clip has a decision yet")
    project = langsmith.read_project(project_name=env.get("LANGSMITH_PROJECT") or LANGSMITH_PROJECT)
    report, matches = build_report(labels, picks, notes, records, project.url)
    out = ROOT / "reports" / "clip_decisions.md"
    out.parent.mkdir(exist_ok=True)
    out.write_text(report, encoding="utf-8")
    print(f"{matches} of {len(records)} match -> {out.relative_to(ROOT)}")
    if failed:
        print(f"Gemini gave no answer for {', '.join(failed)}. Run those again.")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())

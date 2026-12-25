"""python3 -m unittest discover tests"""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import compare_decisions as cd  # noqa: E402


class Report(unittest.TestCase):
    def test_human_review_is_never_a_match(self):
        labels = {c: {"reviewer_decision": d, "is_news_report": "false"} for c, d in
                  [("CLIP-001", "remove"), ("CLIP-002", "allow"), ("CLIP-003", "allow")]}
        records = {c: {"decision": d, "status": "decided" if d else "human_review", "findings": [],
                       "review_reasons": ["bad answer"], "model": "m", "policy_version": "3.0.0",
                       "decided_at": "2026-12-25T00:00:00+00:00"}
                   for c, d in [("CLIP-001", "remove"), ("CLIP-002", "restrict"), ("CLIP-003", None)]}
        notes = {"CLIP-002": {"script_decision": "restrict", "cause": "Footage", "reason": "why"},
                 "CLIP-003": {"script_decision": "remove", "cause": "Stale", "reason": "old"}}
        report, matches = cd.build_report(labels, {c: {"match": "close"} for c in labels}, notes, records, "https://x")
        self.assertEqual(matches, 1)
        self.assertIn("**1 of 3 clips match**", report)
        self.assertIn("| CLIP-001 | remove | remove | yes |", report)
        self.assertIn("| CLIP-002 | restrict | allow | no |", report)
        self.assertIn("| CLIP-003 | human_review | allow | no |", report)
        self.assertIn("- CLIP-003: bad answer", report)
        self.assertIn("| CLIP-002 | restrict | allow | Footage | why |", report)
        self.assertIn("| CLIP-003 | human_review | allow | Not reviewed yet | - |", report)

        del records["CLIP-002"]
        report, matches = cd.build_report(labels, {c: {"match": "close"} for c in labels}, notes, records, "https://x")
        self.assertEqual(matches, 1)
        self.assertIn("**Partial: 1 of 2 clips decided so far match**", report)
        self.assertIn("| CLIP-002 | no answer yet | allow | - |", report)


if __name__ == "__main__":
    unittest.main()

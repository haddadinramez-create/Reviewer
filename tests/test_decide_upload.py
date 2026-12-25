"""python3 -m unittest discover tests"""
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import decide_upload as du  # noqa: E402

POLICY = json.loads((ROOT / "policy/rules.json").read_text(encoding="utf-8"))
LENGTH = 184.17


def answer(decision, *findings, **extra):
    return json.dumps({"decision": decision, **extra, "findings": [
        {"start_s": s, "end_s": e, "rule_id": r} for s, e, r in findings]})


class Check(unittest.TestCase):
    def judge(self, raw):
        return du.judge(raw, POLICY, LENGTH)

    def test_good_answers_are_kept(self):
        for raw, want in [
            (answer("allow"), "allow"),
            (answer("restrict", (50, 54, "VIO-01"), (0, LENGTH, "NEWS-01")), "restrict"),
            (answer("restrict", (50, 54, "VIO-06"), (60, 62, "VIO-09")), "restrict"),
            (answer("remove", (1, 9, "VIO-02"), (20, 30, "DNG-01")), "remove"),
            (answer("allow", (5, 9, "VIO-01"), (0, 20, "NEWS-02")), "allow"),
        ]:
            with self.subTest(raw):
                got = self.judge(raw)
                self.assertEqual((got["status"], got["decision"]), ("decided", want))
                self.assertEqual(got["findings"], json.loads(raw)["findings"])

    def test_bad_answers_go_to_human_review(self):
        for name, raw in {
            "no answer": None,
            "empty": "",
            "not json": "allow",
            "cut short": answer("allow")[:-3],
            "unknown decision": answer("approve"),
            "no findings key": '{"decision": "allow"}',
            "extra field": answer("allow", note="fine"),
            "past the end": answer("restrict", (180, 184.18, "VIO-06")),
            "negative start": answer("restrict", (-1, 4, "VIO-06")),
            "end before start": answer("restrict", (9, 4, "VIO-06")),
            "seconds as text": answer("restrict", ("1", "4", "VIO-06")),
            "retired rule ID": answer("remove", (1, 4, "CHS-01")),
            "process rule ID": answer("allow", (1, 4, "PROC-01")),
            "two rule IDs": answer("restrict", (1, 4, "VIO-06, VIO-09")),
            "list of rule IDs": answer("restrict", (1, 4, ["VIO-06"])),
            "restrict without a rule": answer("restrict"),
            "allow against a remove rule": answer("allow", (1, 4, "VIO-02")),
            "news exception over a remove trigger": answer("restrict", (1, 4, "VIO-04"), (0, 9, "NEWS-01")),
            "remove with an exception": answer("remove", (1, 4, "VIO-02"), (0, 9, "NEWS-01")),
            "brief rule on a long window": answer("restrict", (1, 4, "VIO-09")),
        }.items():
            with self.subTest(name):
                got = self.judge(raw)
                self.assertEqual((got["status"], got["decision"]), ("human_review", None))
                self.assertTrue(got["review_reasons"])

    def test_policy_reproduces_the_reference_set(self):
        clips = json.loads((ROOT / "policy/reference_set.json").read_text(encoding="utf-8"))["clips"]
        import csv
        with open(ROOT / "data/labelled_clips.csv", newline="", encoding="utf-8") as f:
            labels = {r["clip_id"]: r["reviewer_decision"] for r in csv.DictReader(f)}
        for clip_id, entry in clips.items():
            ids = entry["rules"] + ([entry["exception"]] if entry.get("exception") else [])
            self.assertIn(labels[clip_id], du.permitted_decisions(ids, POLICY), clip_id)

    def test_policy_sent_has_every_rule_but_not_the_clips_answer(self):
        text = du.policy_for_model(du.POLICY_MD.read_text(encoding="utf-8"), "CLIP-007")
        self.assertNotIn("CLIP-007", text)
        self.assertNotIn("1:40", text)
        for rule_id in [*POLICY["rules"], *POLICY["exceptions"], "PROC-01", "PROC-05"]:
            self.assertIn(f"`{rule_id}`", text)


if __name__ == "__main__":
    unittest.main()

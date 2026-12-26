"""python3 -m unittest discover tests

Runs the page on a real evidence pack with a stand-in for Gemini. The decision
script itself, its check and its records are the real ones.
"""
import contextlib
import io
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

from streamlit.testing.v1 import AppTest

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "scripts")]
import build_upload_pack as bup  # noqa: E402
import decide_upload as du  # noqa: E402
import upload_page as page  # noqa: E402

PACK = "CLIP-007"  # 184.17 s, with speech


class FakeLangSmith:
    def create_run(self, *args, **kwargs):
        pass

    def read_project(self, project_name):
        return SimpleNamespace(url=f"https://langsmith.test/{project_name}")


def answer(decision, *findings):
    return json.dumps({"decision": decision, "findings": [
        {"start_s": s, "end_s": e, "rule_id": r} for s, e, r in findings]})


class Page(unittest.TestCase):
    def show(self, raw=None, error=None, client=None, pack_error=None):
        """Upload a clip, press the button, and return the page."""
        def ask_gemini(*args, **kwargs):
            if client:
                client.create_run("upload_decision", {}, "chain", id="run-1")
                client.create_run("gemini", {}, "llm", id="run-2")
            if error:
                raise error
            return raw

        def make_pack(data, suffix, clip_id):
            if pack_error:
                raise page.PageError(pack_error)
            folder = Path(tmp) / "packs" / clip_id
            shutil.copytree(ROOT / "packs" / PACK, folder)
            info = json.loads((folder / "pack.json").read_text(encoding="utf-8"))
            (folder / "pack.json").write_text(json.dumps({**info, "clip_id": clip_id, "has_sound": True}), encoding="utf-8")

        @contextlib.contextmanager
        def no_trace(*args, **kwargs):
            yield lambda result: None

        with tempfile.TemporaryDirectory() as tmp, \
                mock.patch.object(du, "ROOT", Path(tmp)), \
                mock.patch.object(du, "read_env", lambda: {"GEMINI_API_KEY": "secret"}), \
                mock.patch.object(du, "langsmith_client", lambda env: client), \
                mock.patch.object(du, "trace_decision", no_trace), \
                mock.patch.object(du, "ask_gemini", side_effect=ask_gemini) as self.gemini, \
                mock.patch.object(page, "missing_tools", lambda: None), \
                mock.patch.object(page, "make_pack", make_pack), \
                contextlib.redirect_stdout(io.StringIO()):
            at = AppTest.from_string("import upload_page\nupload_page.main()", default_timeout=30).run()
            at.file_uploader[0].upload("clip.mp4", b"video", "video/mp4").run()
            at.button[0].click().run()
            at.run()  # another click anywhere must not ask Gemini again
        self.assertFalse(at.exception)
        self.assertEqual(self.gemini.call_count, 0 if pack_error else 1)
        return at

    def text(self, at):
        return "\n".join(str(e.value) for kind in (at.subheader, at.markdown, at.text, at.warning, at.caption)
                         for e in kind)

    def test_restrict(self):
        text = self.text(self.show(answer("restrict", (50.4, 54.2, "VIO-06"), (60, 62, "VIO-09"))))
        for want in ["Restrict", "Age restricted", "`VIO-06`", "00:00:50 to 00:00:55", "`VIO-09`",
                     "Non-gratuitous real graphic violence", "`validated`"]:
            self.assertIn(want, text)

    def test_allow_and_remove_have_no_age_marker(self):
        for raw, label in [(answer("allow"), "Allow"), (answer("remove", (1, 9, "VIO-02")), "Remove")]:
            with self.subTest(label):
                text = self.text(self.show(raw))
                self.assertIn(f"[{label}]", text)
                self.assertNotIn("Age restricted", text)

    def test_no_decision_label_without_a_checked_answer(self):
        for name, given in {
            "breaks the policy": {"raw": answer("allow", (1, 4, "VIO-02"))},
            "unknown decision": {"raw": answer("approve")},
            "past the end": {"raw": answer("restrict", (180, 999, "VIO-06"))},
            "not json": {"raw": "allow"},
            "Gemini down": {"error": RuntimeError("503 overloaded")},
        }.items():
            with self.subTest(name):
                text = self.text(self.show(**given))
                self.assertIn("`routed_to_human_review`", text)
                self.assertIn("Needs human review", text)
                for label in ["Decision:", "Allow", "Restrict", "Remove", "Age restricted", "allow", "Finding"]:
                    self.assertNotIn(label, text)

    def test_an_unanswered_clip_can_be_tried_again(self):
        down = self.show(error=RuntimeError("Server disconnected without sending a response."))
        self.assertEqual((down.button[0].label, down.button[0].disabled), ("Try again", False))
        self.assertIn("The connection was cut", self.text(down))
        self.assertTrue(self.show(answer("allow")).button[0].disabled)

    def test_no_transcript_goes_to_human_review(self):
        at = self.show(pack_error="The transcript could not be made.")
        text = self.text(at)
        for want in ["`routed_to_human_review`", "Needs human review", "The transcript could not be made."]:
            self.assertIn(want, text)
        for shown in ["Decision:", "`validated`", "Age restricted", "no clear speech", "Finding"]:
            self.assertNotIn(shown, text)
        self.assertEqual((at.button[0].label, at.button[0].disabled), ("Try again", False))

    def test_nothing_from_a_rejected_answer_is_shown(self):
        for raw, hidden in [(answer("restrict", (1, 4, "VIO-99")), "VIO-99"),
                            (answer("restrict", (1, 77, "VIO-09")), "VIO-09"),
                            (answer("restrict", (180, 987, "VIO-06")), "987"),
                            (answer("remove", (1, 4, "VIO-02"), (1, 4, "NEWS-01")), "removal")]:
            with self.subTest(hidden):
                text = self.text(self.show(raw))
                self.assertIn("`routed_to_human_review`", text)
                self.assertNotIn(hidden, text)
                self.assertNotIn("No rule in the policy matched", text)

    def test_trace_link_is_the_decision_run(self):
        text = self.text(self.show(answer("allow"), client=FakeLangSmith()))
        self.assertIn("(https://langsmith.test/youtube-upload-decisions/r/run-1)", text)
        self.assertIn("tracing is off", self.text(self.show(answer("allow"))))


class Helpers(unittest.TestCase):
    def test_trace_is_remembered_on_a_real_langsmith_client(self):
        from langsmith import Client, trace, tracing_context
        client = Client(api_url="http://127.0.0.1:1", api_key="secret", auto_batch_tracing=False,
                        tracing_error_callback=lambda e: None)
        seen = page.remember_trace(client)
        with mock.patch.object(Client, "create_run") as sent, mock.patch.object(Client, "update_run"):
            with tracing_context(enabled=True, client=client), \
                    trace("upload_decision", client=client, project_name="p") as run:
                pass
        self.assertEqual(seen[0], run.id)
        sent.assert_called_once()

    def test_clock(self):
        self.assertEqual((page.clock(59.9), page.clock(59.1, end=True), page.clock(3725)),
                         ("00:00:59", "00:01:00", "01:02:05"))

    def test_evidence_stays_in_the_window(self):
        _, images, transcript = du.load_pack(PACK)
        said, seen = page.evidence({"start_s": 3, "end_s": 60}, images, transcript)
        self.assertEqual(len(seen), page.MAX_FRAMES)
        self.assertTrue(all(3 <= t <= 60 for t, _ in seen))
        self.assertEqual(said[0]["start"], 2.84)
        self.assertEqual(len(page.evidence({"start_s": 2.5, "end_s": 3}, images, transcript)[1]), 1)

    @unittest.skipUnless(shutil.which("ffmpeg"), "needs ffmpeg")
    def test_packs_from_uploads(self):
        def make(name, *sources):
            inputs = [a for s in sources for a in ("-f", "lavfi", "-i", s)]
            subprocess.run(["ffmpeg", "-v", "error", *inputs, str(tmp / name)], check=True)
            return tmp / name

        with tempfile.TemporaryDirectory() as folder, contextlib.redirect_stderr(io.StringIO()):
            tmp = Path(folder)
            silent = make("silent.mp4", "testsrc=duration=3:size=64x64:rate=5")
            sound = make("sound.mp4", "testsrc=duration=3:size=64x64:rate=5", "sine=duration=3")
            broken = tmp / "broken.mp4"
            broken.write_bytes(b"not a video")

            info = bup.build_pack(silent, "UPLOAD-1", tmp / "packs")
            self.assertEqual((info["has_sound"], info["frames"], info["segments"]), (False, 2, 0))
            with mock.patch.object(du, "ROOT", tmp):
                self.assertEqual([t for t, _ in du.load_pack("UPLOAD-1")[1]], [0, 2])

            # Speech that could not be written down must stop the clip, not leave an empty transcript.
            bad_model = tmp / "bad.bin"
            bad_model.write_bytes(b"not a model")
            with mock.patch.object(bup, "MODEL", bad_model), self.assertRaises(bup.PackError):
                bup.build_pack(sound, "UPLOAD-2", tmp / "packs")
            self.assertFalse((tmp / "packs/UPLOAD-2/pack.json").exists())
            with self.assertRaises(bup.PackError):
                bup.build_pack(broken, "UPLOAD-3", tmp / "packs")

    def test_same_video_reuses_its_pack_under_a_new_id(self):
        with tempfile.TemporaryDirectory() as folder, mock.patch.object(page, "ROOT", Path(folder)), \
                mock.patch.object(du, "ROOT", Path(folder)), mock.patch.object(bup, "build_pack") as build:
            tmp = Path(folder)
            (tmp / "uploads").mkdir()
            (tmp / "uploads/UPLOAD-1.mp4").write_bytes(b"one")
            shutil.copytree(ROOT / "packs" / PACK, tmp / "packs/UPLOAD-1")
            page.make_pack(b"one", ".mp4", "UPLOAD-2")
            build.assert_not_called()
            _, images, transcript = du.load_pack("UPLOAD-2")
            old = (ROOT / "packs" / PACK / "transcript.jsonl").read_text(encoding="utf-8")
            self.assertEqual([s["text"] for s in transcript], [json.loads(line)["text"] for line in old.splitlines()])
            self.assertEqual(len(images), 93)
            self.assertEqual({s["clip_id"] for s in transcript}, {"UPLOAD-2"})
            page.make_pack(b"two", ".mp4", "UPLOAD-3")
            build.assert_called_once()

    def test_blocked_program_is_explained(self):
        with mock.patch.object(subprocess, "run", side_effect=OSError("blocked this file")), \
                self.assertRaisesRegex(bup.PackError, "ffmpeg could not be started: blocked this file"):
            bup.can_transcribe()

    def clean(self, *texts):
        lines = [{"start": n * 1000, "end": n * 1000 + 900, "text": t} for n, t in enumerate(texts)]
        return [s["text"] for s in bup.clean(lines, "UPLOAD-1", len(texts))]

    def test_only_speech_is_kept(self):
        speech = ["Police say he fled.", "\u041e\u043d \u0443\u0431\u0435\u0436\u0430\u043b", "\u4ed6\u8dd1\u4e86", "Caf\u00e9."]
        self.assertEqual(self.clean(*speech, "[NOISE]", "(dramatic music)", "\u266a"), speech)
        for broken in ["\u17c7 Battleground", "\u1187 Adventure", "a\ufffdrim", "no " * 60]:
            with self.subTest(broken):
                self.assertEqual(self.clean(*speech, broken), speech)
        self.assertEqual(self.clean(*speech * 3, "Go.", "Go.", "Go."), speech * 3)

    def test_a_transcript_that_is_mostly_broken_is_dropped_whole(self):
        self.assertEqual(self.clean("They didn't know.", "Go.", "Go.", "Go.", "The whole night"), [])


if __name__ == "__main__":
    unittest.main()

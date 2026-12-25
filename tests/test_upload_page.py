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
    def show(self, raw=None, error=None, client=None):
        """Upload a clip, press the button, and return the page."""
        def ask_gemini(*args, **kwargs):
            if client:
                client.create_run("upload_decision", {}, "chain", id="run-1")
                client.create_run("gemini", {}, "llm", id="run-2")
            if error:
                raise error
            return raw

        def build_pack(video, clip_id):
            folder = Path(tmp) / "packs" / clip_id
            shutil.copytree(ROOT / "packs" / PACK, folder)
            info = json.loads((folder / "pack.json").read_text(encoding="utf-8"))
            (folder / "pack.json").write_text(json.dumps({**info, "clip_id": clip_id}), encoding="utf-8")

        @contextlib.contextmanager
        def no_trace(*args, **kwargs):
            yield lambda result: None

        with tempfile.TemporaryDirectory() as tmp, \
                mock.patch.object(du, "ROOT", Path(tmp)), \
                mock.patch.object(du, "read_env", lambda: {"GEMINI_API_KEY": "secret"}), \
                mock.patch.object(du, "langsmith_client", lambda env: client), \
                mock.patch.object(du, "trace_decision", no_trace), \
                mock.patch.object(du, "ask_gemini", side_effect=ask_gemini) as self.gemini, \
                mock.patch.object(page, "missing_tools", lambda: []), \
                mock.patch.object(page, "save_video", lambda *args: None), \
                mock.patch.object(page, "build_pack", build_pack), \
                contextlib.redirect_stdout(io.StringIO()):
            at = AppTest.from_string("import upload_page\nupload_page.main()", default_timeout=30).run()
            at.file_uploader[0].upload("clip.mp4", b"video", "video/mp4").run()
            at.button[0].click().run()
            at.run()  # another click anywhere must not ask Gemini again
        self.assertFalse(at.exception)
        self.assertEqual(self.gemini.call_count, 1)
        return at

    def text(self, at):
        return "\n".join(str(e.value) for kind in (at.subheader, at.markdown, at.text, at.warning, at.caption)
                         for e in kind)

    def test_restrict(self):
        text = self.text(self.show(answer("restrict", (50.4, 54.2, "VIO-06"), (60, 62, "VIO-09"))))
        for want in ["Restrict", "Age restricted", "`VIO-06`", "00:00:50 to 00:00:55", "`VIO-09`",
                     "Non-gratuitous real graphic violence", "`passed`"]:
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
    def test_uploads_without_sound_or_picture(self):
        with tempfile.TemporaryDirectory() as tmp, mock.patch.object(page, "ROOT", Path(tmp)), \
                contextlib.redirect_stderr(io.StringIO()):
            made = Path(tmp) / "made.mp4"
            subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "testsrc=duration=3:size=64x64:rate=5",
                            str(made)], check=True)
            video = page.save_video(made.read_bytes(), ".mp4", "UPLOAD-1")
            kinds = page.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type", "-of", "csv=p=0",
                              video], "")
            self.assertEqual(kinds.split(), ["video", "audio"])
            with self.assertRaises(page.PageError):
                page.save_video(b"not a video", ".mp4", "UPLOAD-2")


if __name__ == "__main__":
    unittest.main()

"""python3 -m unittest discover tests

Runs the script against local stand-ins for Gemini and LangSmith.
"""
import contextlib
import gzip
import io
import json
import shutil
import sys
import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import decide_upload as du  # noqa: E402

ANSWER = json.dumps({"decision": "restrict", "findings": [{"start_s": 1, "end_s": 4, "rule_id": "VIO-06"}]})


class LangSmith(BaseHTTPRequestHandler):
    def reply(self, body=b"{}"):
        self.send_response(self.server.status)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        self.reply()

    def do_POST(self):
        if self.headers.get("Transfer-Encoding") == "chunked":
            data = b""
            while size := int(self.rfile.readline(), 16):
                data += self.rfile.read(size)
                self.rfile.readline()
            self.rfile.readline()
        else:
            data = self.rfile.read(int(self.headers.get("Content-Length", 0)))
        if self.headers.get("Content-Encoding") == "gzip":
            data = gzip.decompress(data)
        elif self.headers.get("Content-Encoding") == "zstd":
            import zstandard
            data = zstandard.ZstdDecompressor().stream_reader(io.BytesIO(data)).read()
        self.server.received.append(data)
        self.reply()

    do_PATCH = do_POST

    def log_message(self, *args):
        pass


class Tracing(unittest.TestCase):
    def run_script(self, status=200, gemini_error=None, **settings):
        """Run CLIP-004. Returns (exit code, saved decision, everything LangSmith got, stderr)."""
        from google.genai import models, types

        server = ThreadingHTTPServer(("127.0.0.1", 0), LangSmith)
        server.status, server.received = status, []
        threading.Thread(target=server.serve_forever, daemon=True).start()
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        env = {"GEMINI_API_KEY": "gemini-secret", "LANGSMITH_API_KEY": "langsmith-secret",
               "LANGSMITH_TRACING": "true",
               "LANGSMITH_ENDPOINT": f"http://127.0.0.1:{server.server_port}", **settings}

        def gemini(self, *, model, contents, config):
            if gemini_error:
                raise gemini_error
            return types.GenerateContentResponse(candidates=[types.Candidate(
                content=types.Content(role="model", parts=[types.Part.from_text(text=ANSWER)]))])

        err = io.StringIO()
        with tempfile.TemporaryDirectory() as tmp:
            shutil.copytree(ROOT / "packs/CLIP-004", Path(tmp) / "packs/CLIP-004")
            with mock.patch.object(du, "ROOT", Path(tmp)), \
                    mock.patch.object(du, "read_env", lambda: env), \
                    mock.patch.object(models.Models, "generate_content", gemini), \
                    mock.patch.object(sys, "argv", ["decide_upload.py", "CLIP-004"]), \
                    contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(err):
                code = du.main()
            saved = json.loads((Path(tmp) / "decisions/CLIP-004.json").read_text(encoding="utf-8"))
        return code, saved, b"".join(server.received).decode("utf-8", "replace"), err.getvalue()

    def test_trace_holds_the_whole_decision_but_no_key(self):
        code, saved, sent, _ = self.run_script()
        self.assertEqual((code, saved["decision"]), (0, "restrict"))
        for text in ["upload_decision", "CLIP-004", "MODERATION POLICY", "Frames, each after its time",
                     "data:image/jpeg;base64,", "You are the upload decision step", "VIO-06", "youtube-upload-decisions"]:
            self.assertIn(text, sent)
        self.assertEqual(sent.count("data:image/jpeg;base64,"), saved_frames("CLIP-004"))
        self.assertNotIn("gemini-secret", sent)
        self.assertNotIn("langsmith-secret", sent)

    def test_failed_gemini_call_is_traced_as_human_review(self):
        code, saved, sent, _ = self.run_script(gemini_error=RuntimeError("503 overloaded"))
        self.assertEqual((code, saved["status"]), (1, "human_review"))
        self.assertIn("503 overloaded", sent)
        self.assertIn("human_review", sent)

    def test_langsmith_refusing_or_unreachable_does_not_change_the_decision(self):
        for settings in ({"status": 403}, {"LANGSMITH_ENDPOINT": "http://127.0.0.1:1"}):
            with self.subTest(settings):
                code, saved, _, err = self.run_script(**settings)
                self.assertEqual((code, saved["decision"]), (0, "restrict"))
                self.assertIn("LangSmith trace not saved", err)

    def test_off_without_a_key_or_when_switched_off(self):
        for settings in ({"LANGSMITH_API_KEY": ""}, {"LANGSMITH_TRACING": "false"}, {"LANGSMITH_TRACING": ""}):
            with self.subTest(settings):
                code, saved, sent, _ = self.run_script(**settings)
                self.assertEqual((code, saved["decision"], sent), (0, "restrict", ""))


def saved_frames(clip_id):
    return json.loads((ROOT / "packs" / clip_id / "pack.json").read_text(encoding="utf-8"))["frames"]


if __name__ == "__main__":
    unittest.main()

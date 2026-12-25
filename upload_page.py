"""Upload page: one clip in, one upload decision out.

    python -m streamlit run upload_page.py

The page turns the uploaded video into an evidence pack with
scripts/build_packs.py, then calls decide_clip() in scripts/decide_upload.py.
Both scripts are used as they are. Setup is in docs/UPLOAD_PAGE.md.

decide_clip() returns time windows and rule IDs only. The rationale shown for a
finding is the policy's own text for that rule, and the evidence is what the
pack holds inside the window. Neither is Gemini's wording.
"""
import importlib.util
import json
import math
import os
import shutil
import subprocess
import sys
import tempfile
import uuid
from datetime import datetime
from pathlib import Path

import streamlit as st

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "scripts"))
import decide_upload as du  # noqa: E402

MODEL = "gemini-3.6-flash"  # the script's default, gemini-3.8-flash, was overloaded on 2026-12-25
VIDEO_TYPES = ["mp4", "mov", "m4v", "webm", "mkv", "avi"]
MAX_FRAMES = 4
COLOURS = {"allow": "green", "restrict": "orange", "remove": "red"}


class PageError(Exception):
    """A problem to show in plain words. No decision was made."""


# --- From video to evidence pack -------------------------------------------

def missing_tools():
    missing = [t for t in ("ffmpeg", "ffprobe") if shutil.which(t) is None]
    if importlib.util.find_spec("whisper") is None:
        missing.append("openai-whisper")
    return missing


def run(command, problem):
    """Run a command and return its output. PYTHONUTF8 keeps non-English speech intact on Windows."""
    done = subprocess.run([str(c) for c in command], capture_output=True, text=True, encoding="utf-8",
                          errors="replace", env={**os.environ, "PYTHONUTF8": "1"})
    if done.returncode:
        print(done.stderr, file=sys.stderr)
        raise PageError(problem)
    return done.stdout


def save_video(data, suffix, clip_id):
    """Save the upload under its clip ID and return the file the pack is built from."""
    folder = ROOT / "uploads"
    folder.mkdir(exist_ok=True)
    video = folder / f"{clip_id}{suffix}"
    video.write_bytes(data)
    unreadable = "This file could not be read as a video."
    info = json.loads(run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type:format=duration",
                           "-of", "json", video], unreadable))
    kinds = {s.get("codec_type") for s in info.get("streams", [])}
    if "video" not in kinds or "duration" not in info.get("format", {}):
        raise PageError(unreadable)
    if "audio" in kinds:
        return video
    # Whisper stops on a file with no sound track, so give it a silent one.
    silent = folder / f"{clip_id}-silent.mkv"
    run(["ffmpeg", "-v", "error", "-y", "-i", video, "-f", "lavfi", "-i", "anullsrc=r=16000:cl=mono",
         "-map", "0:v:0", "-map", "1:a", "-c:v", "copy", "-shortest", silent], unreadable)
    return silent


def build_pack(video, clip_id):
    with tempfile.TemporaryDirectory() as tmp:
        wanted = Path(tmp) / "wanted.txt"
        wanted.write_text(f"{clip_id} {video.name}\n", encoding="utf-8")
        run([sys.executable, ROOT / "scripts/build_packs.py", wanted, video.parent, ROOT / "packs"],
            "The frames and transcript could not be made from this video. The terminal shows the details.")


# --- Decision --------------------------------------------------------------

def remember_trace(client):
    """Note the ID of the first run the script sends to LangSmith, which is the decision itself."""
    seen = []
    if client is None:
        return seen

    class Remembering(type(client)):
        __slots__ = ()  # same layout as the client's own class, which does not allow new attributes

        def create_run(self, *args, **kwargs):
            seen.append(kwargs.get("id"))
            return super().create_run(*args, **kwargs)

    try:
        client.__class__ = Remembering
    except TypeError as e:  # no link then, but the decision and its trace go ahead
        print(f"LangSmith link not available: {e}", file=sys.stderr)
    return seen


def trace_link(client, seen, project):
    """The LangSmith address of the decision, or None. A tracing problem never affects the decision."""
    if client is None or not seen or not seen[0]:
        return None
    try:
        return f"{client.read_project(project_name=project).url}/r/{seen[0]}"
    except Exception as e:
        print(f"LangSmith link not available: {type(e).__name__}", file=sys.stderr)
        return None


def decide(clip_id):
    """Run the decision script on a finished pack."""
    try:
        env = du.read_env()
        client = du.langsmith_client(env)
        seen = remember_trace(client)
        record, call_failed = du.decide_clip(clip_id, MODEL, env, client)
    except SystemExit as e:  # how the script reports a missing key or an incomplete pack
        raise PageError(str(e)) from e
    return {"record": record, "call_failed": call_failed, "traced": client is not None,
            "trace_url": trace_link(client, seen, env.get("LANGSMITH_PROJECT") or du.LANGSMITH_PROJECT)}


# --- What the page shows ---------------------------------------------------

def clock(seconds, end=False):
    """HH:MM:SS. A start rounds down and an end rounds up, so the window is never cut short."""
    whole = math.ceil(seconds) if end else math.floor(seconds)
    return f"{whole // 3600:02d}:{whole // 60 % 60:02d}:{whole % 60:02d}"


def rationale(rule_id, policy):
    return (policy["rules"].get(rule_id) or policy["exceptions"][rule_id])["summary"]


def evidence(finding, images, transcript):
    """The transcript lines and up to MAX_FRAMES frames inside a finding's window."""
    start, end = finding["start_s"], finding["end_s"]
    said = [s for s in transcript if s["start"] < end and s["end"] > start]
    seen = [i for i in images if start <= i[0] <= end]
    if not seen and images:  # a window that falls between two frames
        seen = [min(images, key=lambda i: abs(i[0] - (start + end) / 2))]
    if len(seen) > MAX_FRAMES:
        seen = [seen[round(n * (len(seen) - 1) / (MAX_FRAMES - 1))] for n in range(MAX_FRAMES)]
    return said, seen


def plain_reason(reason):
    """A failed check in words that do not repeat the rejected decision."""
    if "does not follow from" in reason:
        return "The answer's decision did not match the rules it cited."
    if reason.startswith("decision:"):
        return "The answer did not give one valid decision."
    return reason[:300]


def show_finding(number, finding, policy, images, transcript):
    said, seen = evidence(finding, images, transcript)
    with st.container(border=True):
        st.markdown(f"**Finding {number}: `{finding['rule_id']}`**")
        st.markdown(f"**Harm window:** {clock(finding['start_s'])} to {clock(finding['end_s'], end=True)}")
        st.markdown("**Rationale** (the policy's text for this rule)")
        st.text(rationale(finding["rule_id"], policy))
        st.markdown("**Evidence** (from the clip, inside the harm window)")
        if said:
            st.text("\n".join(f"{clock(s['start'])}  {s['text']}" for s in said))
        else:
            st.caption("No clear speech in this window.")
        if seen:
            for column, (t, image) in zip(st.columns(MAX_FRAMES), seen):
                column.image(image, caption=clock(t))


def show_result(clip_id, result):
    record = result["record"]
    decided = record["status"] == "decided"
    if decided:
        decision = record["decision"]
        marker = " :orange-badge[🔞 Age restricted]" if decision == "restrict" else ""
        st.subheader(f"Decision: :{COLOURS[decision]}[{decision.capitalize()}]{marker}")
    else:
        st.subheader("Needs human review")
        st.warning("Gemini did not give an answer, so no automatic decision was made."
                   if result["call_failed"] else
                   "Gemini's answer failed the check, so no automatic decision was made.")

    st.markdown(f"**validation_status:** `{'passed' if decided else 'routed_to_human_review'}`")
    if result["trace_url"]:
        st.markdown(f"**LangSmith trace:** [open this decision]({result['trace_url']})")
    else:
        st.markdown("**LangSmith trace:** " + ("not available, LangSmith could not be reached"
                                               if result["traced"] else "tracing is off in `.env`"))

    if decided:
        policy = json.loads(du.RULES_JSON.read_text(encoding="utf-8"))
        _, images, transcript = du.load_pack(clip_id)
        if not record["findings"]:
            st.write("No rule in the policy matched this clip.")
        for number, finding in enumerate(record["findings"], 1):
            show_finding(number, finding, policy, images, transcript)
    else:
        st.markdown("**Why it needs a person**")
        for reason in dict.fromkeys(map(plain_reason, record["review_reasons"])):
            st.text(f"• {reason}")
    st.caption(f"{clip_id} · {record['model']} · policy v{record['policy_version']}")


def main():
    st.set_page_config(page_title="Video upload decision", page_icon="🎬")
    st.title("Video upload decision")

    if missing := missing_tools():
        st.error(f"Not installed yet: {', '.join(missing)}. The steps are in docs/UPLOAD_PAGE.md.")
        st.stop()

    upload = st.file_uploader("Choose one clip", type=VIDEO_TYPES)
    if upload is None:
        st.session_state.pop("done", None)
        return
    st.video(upload)

    # Streamlit reruns this file on every click. The result is kept, so only the button uses a Gemini request.
    done = st.session_state.get("done")
    if done and done["file_id"] != upload.file_id:
        done = None
    answered = done is not None and not done["result"]["call_failed"]  # an unanswered clip can be tried again
    if st.button("Get decision", type="primary", disabled=answered):
        clip_id = f"UPLOAD-{datetime.now():%Y%m%d-%H%M%S}-{uuid.uuid4().hex[:4]}"
        try:
            with st.spinner("Taking frames and writing the transcript...", show_time=True):
                build_pack(save_video(upload.getvalue(), Path(upload.name).suffix.lower(), clip_id), clip_id)
            with st.spinner("Asking Gemini for a decision...", show_time=True):
                result = decide(clip_id)
        except PageError as e:
            st.error(f"No decision was made. {e}")
            return
        st.session_state["done"] = {"file_id": upload.file_id, "clip_id": clip_id, "result": result}
        st.rerun()
    if done:
        show_result(done["clip_id"], done["result"])


if __name__ == "__main__":
    main()

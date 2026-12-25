# Reviewer

Video moderation for uploads: the policy that decides whether a video is left
up, age-restricted or removed, the labelled reference clips behind it, and
(later) the filter, reviewer queue and Video upload decision page that apply it.

Every stage cites rule IDs from [`policy/MODERATION_POLICY.md`](policy/MODERATION_POLICY.md).

## Layout

| Path | What it is |
|---|---|
| `policy/MODERATION_POLICY.md` | Moderation policy: rule IDs (VIO, CSAM-ADJ, SH, DNG, NEWS), remove triggers, process rules |
| `docs/PROMPT.md` | The prompt the policy is written against |
| `policy/rules.json` | Machine-readable rules for later stages |
| `policy/reference_set.json` | Lena Okafor's twelve clips mapped to rule IDs |
| `data/labelled_clips.csv` | The twelve hand-labelled clips |
| `data/clip_picks.csv` | XD-Violence clip picked for each labelled clip; CLIP-003, 006, 008 and 011 are stand-ins, three from the training split |
| `data/clip_notes.csv` | Notes for the report, written by hand: why the script got a clip wrong, and what the news clips show |
| `data/guidelines_extract.md` | YouTube Community Guidelines enforcement extract |
| `packs/CLIP-001` … `packs/CLIP-012` | Evidence packs: frames every 2 s, timed transcript and `pack.json` per clip (source videos not committed) |
| `docs/EVIDENCE_PACK.md` | Evidence pack layout and the timing rule: frames every 2 s, transcript lines, source offset |
| `scripts/fetch_clips.py`, `scripts/build_packs.py` | Fetch the picked XD-Violence files and build the evidence packs (needs `pip install openai-whisper`) |
| `scripts/check_reference_set.py` | Checks the policy reproduces all twelve labels (`python3 scripts/check_reference_set.py`) |
| `docs/DECISION_PROMPT.md` | The request behind the upload decision script, and how it was read |
| `scripts/decide_upload.py` | Asks Gemini for one clip's decision and checks the answer; failed answers go to human review (`python3 scripts/decide_upload.py CLIP-007`) |
| `scripts/compare_decisions.py` | Decides all 12 clips and compares them with Lena's labels |
| `docs/COMPARISON_PROMPT.md` | The request behind the 12-clip comparison, and how it was read |
| `reports/clip_decisions.md` | The clip decision report: script decision, Lena's label, match, total |
| `docs/TRACING.md` | LangSmith tracing: setup, what is sent, how to turn it off |
| `scripts/build_upload_pack.py` | Builds the evidence pack for one uploaded clip with ffmpeg alone |
| `upload_page.py` | The upload page: takes one clip and shows its decision ([setup](docs/UPLOAD_PAGE.md)) |
| `docs/PAGE_PROMPT.md` | The request behind the upload page, with Ramez's sign-off notes |
| `decisions/` | One decision file per clip, written by `scripts/decide_upload.py` |
| `tests/` | Tests for the answer check (`python3 -m unittest discover tests`) |

The decision script needs `pip install -r requirements.txt` and a `.env` file at
the repo root holding `GEMINI_API_KEY=...`. Git ignores `.env`. It can
also trace each decision to LangSmith ([setup](docs/TRACING.md)).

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
| `data/guidelines_extract.md` | YouTube Community Guidelines enforcement extract |
| `packs/CLIP-001` … `packs/CLIP-012` | Evidence packs: frames every 2 s, timed transcript and `pack.json` per clip (source videos not committed) |
| `docs/EVIDENCE_PACK.md` | Evidence pack layout and the timing rule: frames every 2 s, transcript lines, source offset |
| `scripts/fetch_clips.py`, `scripts/build_packs.py` | Fetch the picked XD-Violence files and build the evidence packs |
| `scripts/check_reference_set.py` | Checks the policy reproduces all twelve labels (`python3 scripts/check_reference_set.py`) |

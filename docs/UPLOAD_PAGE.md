# Upload page

[`upload_page.py`](../upload_page.py) takes one uploaded clip, builds its
evidence pack, runs `scripts/decide_upload.py` on it and shows the result.

## Set up once (Windows PowerShell, in the Reviewer folder)

1. Install ffmpeg, which takes the frames and writes the transcript:

   ```powershell
   winget install Gyan.FFmpeg
   ```

2. **Close the terminal and open a new one**, so that it finds ffmpeg. If you use
   the terminal inside VS Code, close VS Code fully and open it again.
3. Install the Python packages:

   ```powershell
   python -m pip install -r requirements.txt
   ```

`.env` needs `GEMINI_API_KEY`. The trace link also needs the LangSmith settings in
[TRACING.md](TRACING.md).

## Start the page

```powershell
python -m streamlit run upload_page.py
```

It opens in your browser. Press Ctrl+C in the terminal to stop it. The first clip
takes longer, because the page downloads the speech model (466 MB) once.

## What it shows

| Item | Where it comes from |
|---|---|
| Decision, and **Age restricted** on `restrict` | `decision` in the script's record |
| Rule ID and harm window | Each finding. A start rounds down and an end rounds up to a whole second |
| Rationale | The policy's text for that rule, from `policy/rules.json` |
| Evidence | The transcript lines and up to four frames inside the harm window |
| `validation_status` | `validated` when the script's `status` is `decided`, otherwise `routed_to_human_review` |
| Transcript | How much speech was found, or that the video has no sound track |
| LangSmith trace | A link to that decision's own trace |

- **The rationale and evidence are not Gemini's words.** The script asks Gemini only
  for a decision, seconds and rule IDs.
- **No decision label without a checked answer.** A failed check and a failed Gemini
  call both show `routed_to_human_review`. The rejected answer is not shown. It stays
  in the decision file.

## The transcript

The page uses the same Whisper `small` model as the 12 clip packs, but runs it with
ffmpeg's built-in `whisper` filter. The Python Whisper package needs torch, and
Windows can block torch ("An Application Control policy has blocked this file").
Leave that protection on. The page does not need torch.

- **No transcript, no decision.** If the transcript can't be made, the page says so
  and nothing goes to Gemini. That is different from "no clear speech found".
- **Doubtful lines are left out by their text**, such as `(dramatic music)`, broken
  characters and a line repeated three times. If more than a quarter of the lines are
  like that, the whole transcript is left out. ffmpeg gives no confidence figures, so
  this check is weaker than the one in [EVIDENCE_PACK.md](EVIDENCE_PACK.md), and an
  invented line can still get through.
- "This ffmpeg cannot write transcripts" means ffmpeg is too old. Run
  `winget upgrade Gyan.FFmpeg`, then open a new terminal.

## When Gemini does not answer

- **Press Try again.** The frames and transcript are kept, also if you close the page
  and upload the same video later. Each try uses at least one more Gemini request.
- **"The connection was cut before Gemini answered"** at about 60 seconds each time
  points to something between your PC and Google that closes slow connections, such as
  a VPN or a security program's web filter. Shorter clips answer faster and may get through.

## Good to know

- Each press of **Get decision** uses at least one Gemini request. The free tier
  allowed 20 a day per model on 2026-12-25.
- The page uses `gemini-3.6-flash`, set by `MODEL` at the top of the file.
- Clips of several minutes are slow, and Gemini may not answer for them.
- Each new try gets its own ID, such as `UPLOAD-20261225-134248-44e2`. Its video, pack
  and decision stay on your PC in `uploads/`, `packs/` and `decisions/`. Git ignores them.

## Example: the news report clip

[The page after deciding CLIP-007's video](screenshots/news-report-restrict.png):
Restrict, Age restricted, `validated`, and two findings.

| Finding | Harm window |
|---|---|
| `VIO-01` | 00:00:00 to 00:01:54 |
| `NEWS-01` | 00:00:00 to 00:03:05 |

- **The result is real.** Ramez's PC got it from Gemini on 2026-12-25 at 14:31 UTC, as
  `UPLOAD-20261225-182916-7e18`.
- **The picture was taken later.** Gemini's daily limit was used up, so the page showed that
  saved record again, without a new call. The result was not edited.
- **Results for this clip vary.** Earlier runs from its committed pack, including the saved
  `decisions/CLIP-007.json`, said allow with no findings. Lena's label is restrict.

## Prompt record

As sent by Ramez on 2026-12-25:

> Build a Streamlit page that takes one uploaded clip, runs my existing upload decision script on it unchanged, and shows the decision with an Age restricted marker on restrict, each finding's rule ID, harm window as HH:MM:SS, rationale and evidence, plus validation_status, the LangSmith trace link and a spinner while it runs. If validation fails, show routed_to_human_review and no decision label.

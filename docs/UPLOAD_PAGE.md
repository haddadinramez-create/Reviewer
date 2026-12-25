# Upload page

[`upload_page.py`](../upload_page.py) takes one uploaded clip, builds its
evidence pack, runs `scripts/decide_upload.py` on it and shows the result.

## Set up once (Windows PowerShell, in the Reviewer folder)

1. Install ffmpeg, which takes the frames:

   ```powershell
   winget install Gyan.FFmpeg
   ```

2. **Close the terminal and open a new one**, so that it finds ffmpeg. If you use
   the terminal inside VS Code, close VS Code fully and open it again.
3. Install the Python packages, including Whisper, which writes the transcript:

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
takes longer, because Whisper downloads its speech model (about 460 MB) once.

## What it shows

| Item | Where it comes from |
|---|---|
| Decision, and **Age restricted** on `restrict` | `decision` in the script's record |
| Rule ID and harm window | Each finding. A start rounds down and an end rounds up to a whole second |
| Rationale | The policy's text for that rule, from `policy/rules.json` |
| Evidence | The transcript lines and up to four frames inside the harm window |
| `validation_status` | `passed` when the script's `status` is `decided`, otherwise `routed_to_human_review` |
| LangSmith trace | A link to that decision's own trace |

- **The rationale and evidence are not Gemini's words.** The script asks Gemini only
  for a decision, seconds and rule IDs.
- **No decision label without a checked answer.** A failed check and a failed Gemini
  call both show `routed_to_human_review`. The rejected answer is not shown. It stays
  in the decision file.

## Good to know

- Each press of **Get decision** uses at least one Gemini request. The free tier
  allowed 20 a day per model on 2026-12-25.
- The page uses `gemini-3.6-flash`, set by `MODEL` at the top of the file.
- Clips of several minutes are slow, and Gemini may not answer for them.
- Each upload gets its own ID, such as `UPLOAD-20261225-134248-44e2`. Its video, pack
  and decision stay on your PC in `uploads/`, `packs/` and `decisions/`. Git ignores them.

## Prompt record

As sent by Ramez on 2026-12-25:

> Build a Streamlit page that takes one uploaded clip, runs my existing upload decision script on it unchanged, and shows the decision with an Age restricted marker on restrict, each finding's rule ID, harm window as HH:MM:SS, rationale and evidence, plus validation_status, the LangSmith trace link and a spinner while it runs. If validation fails, show routed_to_human_review and no decision label.

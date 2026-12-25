# LangSmith tracing

`scripts/decide_upload.py` can record every decision in
[LangSmith](https://smith.langchain.com), so you can see exactly what Gemini was
sent, what it answered and what the check made of it.

## Set up (Windows PowerShell)

1. In LangSmith, create a key under Settings > API Keys.
2. Add these to `.env` at the repo root, next to `GEMINI_API_KEY`:

   ```
   LANGSMITH_API_KEY=...
   LANGSMITH_TRACING=true
   LANGSMITH_ENDPOINT=https://aws.api.smith.langchain.com
   ```

   The endpoint must be the region the account is in. This project's account is in
   AWS US. A key sent to another region gets `403 Forbidden`. The
   [regions page](https://docs.langchain.com/langsmith/cloud-regions) lists them all.

3. Install and run:

   ```powershell
   python -m venv .venv
   .venv\Scripts\python -m pip install -r requirements.txt
   .venv\Scripts\python scripts/decide_upload.py CLIP-007
   ```

The trace appears in the LangSmith project `youtube-upload-decisions`. Without
the key, or without `LANGSMITH_TRACING=true`, the script runs with no tracing.

## Optional settings in `.env`

| Setting | Use |
|---|---|
| `LANGSMITH_PROJECT` | Another project name (default `youtube-upload-decisions`) |
| `LANGSMITH_WORKSPACE_ID` | Needed only if the key covers several workspaces |

These are read from `.env` only, not from the system environment.

## What a trace holds

- **`upload_decision`**: the clip ID in, the checked result out. Tagged `allow`,
  `restrict`, `remove` or `human_review`, with the model and policy version.
- **`gemini`**, inside it: the instructions, policy text, every frame and the
  transcript as sent, then the raw answer, token counts and time taken.

So the clip's frames and transcript, and the policy text, are stored in your
LangSmith account. The API keys are not part of the trace.

If LangSmith can't be reached, the script prints a warning and the decision is
saved as usual.

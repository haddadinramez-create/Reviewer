# Prompt record: 12-clip comparison with Lena's labels

The request behind [`scripts/compare_decisions.py`](../scripts/compare_decisions.py)
and [`reports/clip_decisions.md`](../reports/clip_decisions.md), as sent by Ramez
on 2026-12-25.

---

> In youtube-upload-decisions, record every Gemini API call in the upload decision script with LangSmith, using LANGSMITH_API_KEY and LANGSMITH_TRACING from the .env file. Then run the script on all 12 clips in youtube_reviewer_labelled_clips_oct_nov_2026.csv, the Reviewer-Labelled Clip Set. A clip matches when the script's allow, restrict or remove decision equals reviewer_decision. Write a clip decision report with one row per clip showing the script decision, Lena's label from reviewer_decision and whether they match. Add the total match count and the LangSmith project link, and save the report in the repo.

---

## How the scripts read this prompt

- **"youtube-upload-decisions":** the LangSmith project the traces go to. The
  repo is named Reviewer.
- **"youtube_reviewer_labelled_clips_oct_nov_2026.csv":** read as
  `data/labelled_clips.csv`, which holds Lena's 12 labels with `reviewer_decision`.
- **Human review is not a match.** It is not allow, restrict or remove.
- **A clip Gemini has not answered is not counted.** The report marks it as no
  answer yet and gives the total over the clips that were decided.
- **LangSmith also needs `LANGSMITH_ENDPOINT`**, because the account is in the AWS
  US region. See [TRACING.md](TRACING.md).
- **One model for all clips:** gemini-3.6-flash. The script's default,
  gemini-3.8-flash, timed out on the day.

# Prompt record: upload page

The request behind [`upload_page.py`](../upload_page.py), as sent by Ramez on
2026-12-25. Ramez added the last two paragraphs on 2026-12-26, after the page was
built: one names the script the page must use, the other sets the validation rules.

---

> Build a Streamlit page that takes one uploaded clip, runs my existing upload decision script on it unchanged, and shows the decision with an Age restricted marker on restrict, each finding's rule ID, harm window as HH:MM:SS, rationale and evidence, plus validation_status, the LangSmith trace link and a spinner while it runs. If validation fails, show routed_to_human_review and no decision label.
>
> Use the existing script at `scripts/decide_upload.py` to decide each upload, and do not rewrite or replace it.
>
> Show validation_status as "validated" only when the script's status is "decided". In every other case, including a failed Gemini call or a transcript that can't be made, show routed_to_human_review with the reasons and no decision label. Never show the rejected answer, and never say "no problems found" for a clip that failed validation.

---

## Notes from Ramez

- I checked the page against the Upload Decision Page Sign-Off Criteria and changed validation_status from 'passed' to 'validated'
- The news clip now returns restrict with Age restricted and a NEWS-01 finding

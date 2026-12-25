# Prompt record: upload decision script

The request behind [`scripts/decide_upload.py`](../scripts/decide_upload.py),
as sent by Ramez on 2026-12-25.

---

> write a Python script in this repo that makes an upload decision for one clip.
>
> It reads my evidence pack for CLIP-007 and moderation policy v1.0, both already in this repo from earlier stages, and sends both to the Gemini API. Read the key from GEMINI_API_KEY in .env and never print it or write it into any file.
>
> Gemini must return a decision of allow, restrict or remove, plus a list of findings. Each finding has a start second and an end second that both fall inside the clip's length, and exactly one rule ID from moderation policy. A clip with two problems gets two findings.
>
> Check every answer with a Pydantic model. Any answer that fails the check goes to human review, never to allow.
>
> Save the script in the repo, run it on CLIP-007 and save that decision as a file in the repo. Also save this request as a prompt note in the repo. If you cannot find the evidence pack or the policy, ask me before guessing.

---

## How the script reads this prompt

- **"moderation policy v1.0":** the policy in the repo is now v3.0, and v1.0's
  rule IDs are retired. The script uses the current `policy/` files and stores
  the version in each decision.
- **The policy sent to Gemini leaves out the labelled answers.** The policy
  records Lena's label for CLIP-007 (`restrict`, with rule IDs and harm
  window). Sending it would give Gemini the answer. Sections 1 and 7, the
  reference-clip columns and other sentences naming the clip are left out.
- **The check also covers the policy's own logic.** The decision must follow
  from the cited rule IDs (`PROC-02`), and a removal that also cites an
  exception goes to human review (`PROC-05`).
- **Exceptions are findings too.** A news clip can carry `VIO-01` for the
  violence and `NEWS-01` for the exception, each with its own seconds.
- **No answer is a failed answer.** If the Gemini call fails, the clip goes to
  human review.

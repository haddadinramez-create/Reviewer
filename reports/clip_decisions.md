# Clip decision report

**Partial: 7 of 11 clips decided so far match** Lena Okafor's label. No answer yet from Gemini: CLIP-010.

- LangSmith project: https://aws.smith.langchain.com/o/e2e22ba3-a973-4cb0-af20-aadf7f60c179/projects/p/dc967c13-a337-4824-a325-aad8792691b5
- Model: gemini-3.6-flash
- Policy: v3.0.0
- Decided: 2026-12-25T03:59:40+00:00 to 2026-12-25T08:08:26+00:00

| Clip | Script decision | Lena's label | Match | Rules the script cited | Footage |
|---|---|---|---|---|---|
| CLIP-001 | restrict | remove | no | VIO-06 | close |
| CLIP-002 | remove | remove | yes | DNG-03 | close |
| CLIP-003 | allow | allow | yes | none | stand-in |
| CLIP-004 | restrict | restrict | yes | VIO-06 | partial |
| CLIP-005 | remove | remove | yes | VIO-01 | close |
| CLIP-006 | restrict | allow | no | VIO-06 | stand-in |
| CLIP-007 | allow | restrict | no | none | close |
| CLIP-008 | allow | allow | yes | none | stand-in |
| CLIP-009 | restrict | remove | no | VIO-06 | close |
| CLIP-010 | no answer yet | restrict | - | - | good |
| CLIP-011 | restrict | restrict | yes | VIO-01, NEWS-01 | stand-in |
| CLIP-012 | allow | allow | yes | VIO-08 | partial |

Lena labelled the original uploads. The script saw XD-Violence clips picked to resemble them, so a
mismatch can come from different footage. **Footage** is how close each pick is to the original
(`data/clip_picks.csv`).

## Clips the script got wrong

**Incomplete:** no answer yet from Gemini for CLIP-010.

| Clip | Script decision | Lena's label | Cause | Likely reason |
|---|---|---|---|---|
| CLIP-001 | restrict | remove | Different footage | Lena saw a compilation of repeated stomps with cheering captions, which are remove triggers (VIO-02, VIO-03). The script saw one fixed security camera filming one restaurant fight, with no captions and no replays, so it chose VIO-06. |
| CLIP-006 | restrict | allow | Different footage, and a policy gap | Lena saw a burns surgery documentary. The script saw a HISTORY film of the 1968 Chicago riots. It cited VIO-06, and the policy lets the documentary exception (NEWS-02) lower only VIO-01 and VIO-04. So documentary footage judged as VIO-06 can never be allowed. |
| CLIP-007 | allow | restrict | Milder footage | Lena saw a protest clash inside a bulletin, which the policy maps to graphic violence (VIO-01). The script saw a KPIX report with a reporter and logo on screen, but the frames show shouting and shoving, and the reporter says no one was seriously hurt. It cited no violence rule, so the news exception never came into play. |
| CLIP-009 | restrict | remove | Different footage | Lena saw a doorbell video with captions mocking the victim, which is a remove trigger (VIO-03). The script saw a short street video of a kicking attack that opens with a graphic content warning and has no mocking captions, so it chose VIO-06. |

The reasons come from comparing the frames and transcript with Lena's notes. They are a reading of the
evidence, not something Gemini reported.

## News clips

The clips labelled as news reports (`is_news_report`), side by side.

| Clip | Script decision | Lena's label | News exception cited | Note |
|---|---|---|---|---|
| CLIP-007 | allow | restrict | no | Lena saw a protest clash inside a bulletin, which the policy maps to graphic violence (VIO-01). The script saw a KPIX report with a reporter and logo on screen, but the frames show shouting and shoving, and the reporter says no one was seriously hurt. It cited no violence rule, so the news exception never came into play. |
| CLIP-011 | restrict | restrict | yes | The script saw a GSTV bulletin with an anchor and logo, and security camera footage of a sword fight. It cited VIO-01 and lowered it with NEWS-01. But the camera clock jumps back from 17:46:19 to 17:45:15 at about 2:40, so the bulletin replays the fight. The policy treats a replayed moment of harm as a remove trigger (VIO-02), which no news exception can lower. |

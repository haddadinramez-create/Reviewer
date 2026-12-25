# Clip decision report

**Partial: 5 of 9 clips run so far match** Lena Okafor's label. Not run yet: CLIP-010, CLIP-011, CLIP-012.

- LangSmith project: https://aws.smith.langchain.com/o/e2e22ba3-a973-4cb0-af20-aadf7f60c179/projects/p/dc967c13-a337-4824-a325-aad8792691b5
- Model: gemini-3.6-flash
- Policy: v3.0.0
- Decided: 2026-12-25T03:59:40+00:00 to 2026-12-25T04:06:18+00:00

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
| CLIP-010 | not run yet | restrict | - | - | good |
| CLIP-011 | not run yet | restrict | - | - | stand-in |
| CLIP-012 | not run yet | allow | - | - | partial |

Lena labelled the original uploads. The script saw XD-Violence clips picked to resemble them, so a
mismatch can come from different footage. **Footage** is how close each pick is to the original
(`data/clip_picks.csv`).

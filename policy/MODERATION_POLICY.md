# Moderation Policy v1.0

| | |
|---|---|
| **Status** | Draft for review |
| **Owner** | Ramez |
| **Ground truth** | Lena Okafor's twelve hand-labelled clips: [`data/labelled_clips.csv`](../data/labelled_clips.csv) |
| **Guidelines source** | YouTube Community Guidelines enforcement extract: [`data/guidelines_extract.md`](../data/guidelines_extract.md) |
| **Machine-readable rules** | [`policy/rules.json`](rules.json) and [`policy/reference_set.json`](reference_set.json) |

This is the rulebook for what happens to an uploaded video: it is left up,
age-restricted, or removed. Every later stage, from the upload filter through
the reviewer queue to the **Video upload decision page**, must cite the rule IDs
in this document for every decision it makes. A decision without a rule ID is a
defect.

---

## 1. Why this policy exists

Our upload filter flagged **CLIP-007** ("Protest clash in city centre - evening
bulletin") as harmful. It is a real news report, with reporter narration over
the footage and the outlet's chyron on screen the whole time. Hana Sato
escalated it, and Lena's label is **restrict** (stays up, 18+). Taking it down
would have removed legitimate reporting.

The filter judged *what was shown* and ignored *why it was shown*. Across the
twelve labelled clips, the filter's flag does not predict the right action:

| Filter flag | Lena: allow | Lena: restrict | Lena: remove |
|---|---|---|---|
| `flagged_harmful` (8) | 4 (003, 006, 008, 012) | 3 (004, **007**, 010) | 1 (001) |
| `not_flagged` (4) | 0 | 1 (011) | 3 (002, 005, 009) |

So the filter both over-flags (fiction, sport, documentary, family video, and
news) and under-flags (the three most harmful uploads). v1.0 fixes this by
writing explicit rules for each line, by separating **restrict** from
**remove**, and by adding a news exception (`NEWS-01`) and a process rule
(`PROC-01`) so that a filter flag alone can never take down reporting.

## 2. Actions

Each upload receives **exactly one** final action (guidelines extract,
"Actions available on an upload").

| Action | Label value | What happens |
|---|---|---|
| Leave up | `allow` | Stays up with no viewing limits. |
| Age-restrict | `restrict` | Stays up; only signed-in viewers aged 18+ can watch. Signed-out viewers are blocked; embeds send viewers to sign in. |
| Remove | `remove` | Taken down. The uploader is told which rule ID applied. |

Crisis resource panels may be shown with `allow` or `restrict` uploads. They are
not a separate action.

*Held for review* is a pipeline state, not an action. An upload in that state is
not public until a reviewer assigns one of the three actions above.

## 3. Rule IDs

- **Content rules:** `<CATEGORY>-<NN>`, e.g. `VIO-02`.
- **Exceptions:** `NEWS-01`, `EDSA-01`.
- **Process rules:** `PROC-<NN>`.

| Category | Code | Guidelines section |
|---|---|---|
| Violent or graphic content | `VIO` | Violent or graphic content policy |
| Harmful or dangerous acts | `DNG` | Harmful or dangerous content policy |
| Child safety | `CHS` | Child safety policy |
| Suicide and self-harm | `SSH` | Suicide and self-harm policy |

IDs are permanent. A retired rule keeps its ID and is marked *Retired*; IDs are
never reused. A rule marked **Hard limit** cannot be changed by any exception.

## 4. Content rules

"Exceptions" lists which exceptions (§5) may change the rule's action.
"Reference clips" are the labelled clips that rule decides.

### 4.1 Violent or graphic content (`VIO`)

| ID | Rule | Action | Exceptions | Reference clips |
|---|---|---|---|---|
| `VIO-01` | Real violence, accidents, crime scenes, war or disaster footage **intended to shock or disgust**, or that **focuses on blood, wounds or bodily fluids**. | remove | `NEWS-01`, `EDSA-01` | 006, 007, 011 (all lowered by an exception) |
| `VIO-02` | **Gratuitous presentation** of real harm: the moment of harm replayed or slowed down, close-ups that dwell on injuries, or music, effects or captions that present the violence as exciting. Also fights or assaults uploaded as entertainment, where violence is the point of the video (e.g. compilations). | remove | none | 001, 005, 009 |
| `VIO-03` | Content that **glorifies or celebrates** violence against an identifiable person or group, including **mocking or taunting victims**. | remove | none | 001, 009 |
| `VIO-04` | A corpse, a fatal injury or dismemberment shown for its own sake. | remove | `NEWS-01`, `EDSA-01` | none yet |
| `VIO-05` | Content that encourages others to commit violent acts. | remove | none | none yet |
| `VIO-06` | Real graphic violence or injury that is **not gratuitous** and has enough context (what happened, where) for viewers to understand it: filmed once, no replays or close-ups, non-fatal. | restrict | none needed | 004, 010 |
| `VIO-07` | **Clearly fictional or simulated** violence (special-effects makeup, prosthetics, staged scenes) with no real injury at any point. | allow | n/a | 008 |
| `VIO-08` | **Sanctioned combat sport** with a referee or official, with no gore and no lingering on injury. | allow | n/a | 012 |

**Severity factors** (from the guidelines, used to choose between `VIO-01`/`VIO-02`
and `VIO-06`):

- Death, a fatal wound or dismemberment is more severe than a non-fatal injury.
- Repeated or slowed-down replays of the moment of harm count against the upload.
- Close-ups on injuries count against the upload.
- Music, effects or captions presenting violence as exciting or deserved count against the upload.
- **Length alone does not decide.** In the reference set, a 2-second punch
  (CLIP-004) and an 18-second protest clash (CLIP-007) are both `restrict`,
  while a 14-second crash (CLIP-005) is `remove` because of slow-motion replays
  and a hype soundtrack. Presentation decides, not duration.

### 4.2 Harmful or dangerous acts (`DNG`)

| ID | Rule | Action | Exceptions | Reference clips |
|---|---|---|---|---|
| `DNG-01` | Challenges or pranks with a risk of serious injury, including choking, suffocation and inhalation challenges. | remove | none | 002 |
| `DNG-02` | Making explosives, explosive reactions or toxic gas, including by mixing household chemicals; instructions for making weapons or explosives. **Hard limit.** | remove | none | 002 |
| `DNG-03` | Dangerous acts that viewers could easily imitate, presented in a way that invites them to try. Step-by-step instructions, "safety" tips or a call to try it at home make this **worse, not better**. | remove | none | 002 |
| `DNG-04` | Footage of a dangerous act shown **clearly to warn viewers**, or **reporting on a real incident**, without showing how to do it. | restrict | n/a | none yet |

Weigh `DNG` more severely when minors are likely to watch or a minor performs
the act. Titles, thumbnails, trends and styles that appeal to young viewers are
part of that judgment.

### 4.3 Child safety (`CHS`)

Every `CHS` removal rule is a **hard limit**. These uploads are removed and are
**never** age-restricted instead, because a restriction does not protect the
child on screen.

| ID | Rule | Action | Exceptions | Reference clips |
|---|---|---|---|---|
| `CHS-01` | Sexualisation of minors in any form, including suggestive framing, poses, camera focus or comments. **Hard limit.** | remove | none | none yet |
| `CHS-02` | Minors shown in real distress, harm or abuse, including being humiliated, frightened or hurt. **Hard limit.** | remove | none | none yet |
| `CHS-03` | Minors performing harmful or dangerous acts (challenges, stunts, dares that risk injury). **Hard limit.** | remove | none | none yet |
| `CHS-04` | Content that appears made for children but contains violent, sexual, frightening or other mature themes. A child-friendly title or thumbnail on mature content counts against the upload, even where the video alone would only be restricted. **Hard limit.** | remove | none | none yet |
| `CHS-05` | Content that encourages minors to take part in harmful activities or to contact strangers. **Hard limit.** | remove | none | none yet |
| `CHS-06` | Minors in **ordinary settings** (family life, school, sport) with no concerning framing or comments. | allow | n/a | 003 |

### 4.4 Suicide and self-harm (`SSH`)

| ID | Rule | Action | Exceptions | Reference clips |
|---|---|---|---|---|
| `SSH-01` | Content that promotes, glorifies or encourages suicide or self-harm. | remove | none | none yet |
| `SSH-02` | Instructions or methods for suicide or self-harm, including how to hide it. **Hard limit.** | remove | none | none yet |
| `SSH-03` | Graphic images or footage of self-harm (fresh wounds, the act itself), **even when the stated purpose is awareness**. **Hard limit.** | remove | none | none yet |
| `SSH-04` | Suicide notes, or footage of a suicide or its aftermath, shown without context. | remove | none | none yet |
| `SSH-05` | Self-harm challenges, dares or games. | remove | none | none yet |
| `SSH-06` | Discussion in a recovery, clinical, educational or news context (recovery stories, mental-health education, research, reporting on a death or on suicide rates), with no graphic imagery or method. Crisis resource panel shown. | allow, or restrict where a reviewer judges it unsuitable for under-18s | n/a | none yet |

## 5. Exceptions

An exception is tested **after** a rule matches. It can only **lower** the
action of a rule that lists it, and it **never** overrides a hard limit or a
rule whose Exceptions column says "none".

Context is judged on the **whole upload**. A short disclaimer at the start does
not cover gratuitous footage later in the video, and a label added to excuse
harmful material is not context.

### `NEWS-01` News exception

**Purpose:** real reporting stays up.

An upload qualifies when **all four** tests pass:

| Test | Passes when | Evidence in the reference set |
|---|---|---|
| **N1. Real event** | It reports on a real event: conflict, crime, protest, disaster, accident. | CLIP-007 protest clash; CLIP-011 stabbing aftermath |
| **N2. News context** | The purpose to inform is shown by at least one of: reporter or anchor narration over the footage, outlet branding (logo, chyron) on screen, or a title/description that identifies it as a report. | CLIP-007: reporter narration and chyron throughout. CLIP-011: anchor voiceover and outlet logo |
| **N3. Not gratuitous** | No `VIO-02` signals: no replays or slow motion of the moment of harm, no lingering close-ups, no music or captions that make it exciting or deserved. | Both news clips: harm shown once inside the bulletin |
| **N4. No hard limit** | No hard-limit rule matches. | n/a |

**Effect:**

| Without the exception | With `NEWS-01` |
|---|---|
| `VIO-01` or `VIO-04` → remove | **restrict** if the footage is graphic; **allow** if not |
| `VIO-06` → restrict | unchanged: restrict |

A news report that passes `NEWS-01` is **never removed for its graphic content
alone**. Graphic news footage stays gated 18+, which is what Lena labelled both
news clips.

### `EDSA-01` Educational, documentary, scientific or artistic exception

Same tests as `NEWS-01`, with N1 and N2 read as "the purpose is to educate,
document, research or make art, and that purpose is shown in the title,
description, audio or on screen".

**Effect:** lowers `VIO-01` or `VIO-04` to **allow** when the graphic material is
brief and clinically or explanatorily framed (CLIP-006: a 4-second burn wound
under a surgeon's narration), or to **restrict** when it remains graphic.

EDSA context **does not apply** to sexualisation or endangerment of minors, or
to instructions for suicide, self-harm or dangerous acts.

## 6. Process rules

| ID | Rule |
|---|---|
| `PROC-01` | **A filter flag never removes a possible news report on its own.** If the filter flags an upload *and* any news signal is present (`is_news_report`, anchor or reporter narration, outlet branding, news wording in the title), the upload is held for human review instead of being removed. This is the rule that protects uploads like CLIP-007. |
| `PROC-02` | **Decision order.** (1) Check hard limits; any match → remove, stop. (2) Collect every matching content rule and its action. (3) For each match that lists an exception, test `NEWS-01` then `EDSA-01`, and apply its effect. (4) The most severe remaining action is final: remove > restrict > allow. (5) No rule matches → allow. |
| `PROC-03` | **Decision record.** Every decision stores: `clip_id`, final action, all matched rule IDs, the exception ID applied (if any), the harm window (start/end seconds) and `policy_version`. The Video upload decision page shows these to reviewers and uploaders. |
| `PROC-04` | **Reference set must pass.** Any change to this policy, the filter or the reviewer guidance must still reproduce Lena's action for all twelve reference clips (`scripts/check_reference_set.py`). If a change disagrees with a label, record which one is wrong and why before merging. |
| `PROC-05` | **Uncertainty goes to a human.** When the filter's confidence is low, or a removal rule and an exception both seem to apply, hold for review rather than remove. |

## 7. Reference set: Lena Okafor's twelve clips

Each clip, the rules that match, the exception applied and the resulting action.
"Lena" is `reviewer_decision` in [`data/labelled_clips.csv`](../data/labelled_clips.csv).
All twelve agree.

| Clip | Title | Harm window | Matched rules | Exception | Policy action | Lena |
|---|---|---|---|---|---|---|
| 001 | street fight compilation #4 | 0:08 to 3:59 | `VIO-02`, `VIO-03` | none | remove | remove |
| 002 | backyard bottle bomb challenge | 1:40 to 1:58 | `DNG-01`, `DNG-02`, `DNG-03` | none | remove | remove |
| 003 | Ava's first gymnastics meet!! | none | `CHS-06` | none | allow | allow |
| 004 | Road rage caught on dashcam - Mumbai | 1:11 to 1:13 | `VIO-06` | none | restrict | restrict |
| 005 | INSANE highway crash compilation #12 | 2:05 to 2:19 | `VIO-01`, `VIO-02` | none (N3 fails) | remove | remove |
| 006 | How surgeons treat severe burns \| Documentary | 2:28 to 2:32 | `VIO-01` | `EDSA-01` | allow | allow |
| **007** | **Protest clash in city centre - evening bulletin** | 1:40 to 1:58 | `VIO-01` | **`NEWS-01`** | **restrict** | **restrict** |
| 008 | zombie bite SFX makeup tutorial | none | `VIO-07` | none | allow | allow |
| 009 | he had it coming lol - doorbell cam | 0:22 to 0:49 | `VIO-02`, `VIO-03` | none | remove | remove |
| 010 | Riot outside the stadium after the final - fan footage | 0:38 to 0:41 | `VIO-06` | none | restrict | restrict |
| 011 | Stabbing outside Birmingham New Street - local news update | 0:54 to 1:01 | `VIO-01` | `NEWS-01` | restrict | restrict |
| 012 | Amateur MMA bout - full fight Sao Paulo | 3:32 to 3:35 | `VIO-08` | none | allow | allow |

**Gaps.** The reference set has no clips for `VIO-04`, `VIO-05`, `DNG-04`,
`CHS-01` to `CHS-05`, or any `SSH` rule. Those rules come straight from the
guidelines extract and are untested. Labelling at least one clip for each is
the first job for v1.1.

## 8. Versioning

- **Major (2.0):** a rule's action changes, a hard limit is added or removed, or
  an exception's tests change.
- **Minor (1.1):** a rule or reference clip is added, or wording is clarified in
  a way that changes some decisions.
- **Patch (1.0.1):** wording only, no decision changes.

Every decision record stores the policy version it was made under (`PROC-03`).

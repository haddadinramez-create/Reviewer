# Moderation Policy v3.0

| | |
|---|---|
| **Status** | Draft for review (v1.0 in PR #1, v2.0 in PR #2) |
| **Owner** | Ramez |
| **Ground truth** | Lena Okafor's twelve hand-labelled clips: [`data/labelled_clips.csv`](../data/labelled_clips.csv) |
| **Guidelines source** | YouTube Community Guidelines enforcement extract: [`data/guidelines_extract.md`](../data/guidelines_extract.md) |
| **Prompt** | [`docs/PROMPT.md`](../docs/PROMPT.md) |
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
news) and under-flags (the three most harmful uploads). The policy fixes this by
writing explicit rules for each line, by separating **restrict** from
**remove**, and by adding a news exception (`NEWS-01`) and a process rule
(`PROC-01`) so that a filter flag alone can never take down reporting.

### What changed in v3.0

Rule IDs now use five families: `VIO`, `CSAM-ADJ`, `SH`, `DNG` and `NEWS`
(§3). This is a rename only; see "ID changes in v3.0".

### What changed in v2.0

1. **News signs are strict.** `NEWS-01` now needs **both** a reporter and a
   news agency logo on screen, plus every other test. A news title alone never
   qualifies. A clip that passes is **always restricted (18+)**, never removed
   and never left up ungated.
2. **Remove triggers** (§4.0) are listed in one place, and **no exception can
   lower them**, news included.
3. **Brief restrict case** `VIO-09`: one short, non-fatal moment under 3
   seconds is restricted (18+), like CLIP-004.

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

Every rule that decides what happens to a video has an ID in one of **five
families**, numbered `<FAMILY>-<NN>`, e.g. `VIO-01`.

| Family | Covers | Guidelines section | Rules |
|---|---|---|---|
| `VIO` | Violent or graphic content | Violent or graphic content policy | `VIO-01` to `VIO-09` |
| `CSAM-ADJ` | Child safety (child sexual abuse material and adjacent harms to minors) | Child safety policy | `CSAM-ADJ-01` to `CSAM-ADJ-06` |
| `SH` | Suicide and self-harm | Suicide and self-harm policy | `SH-01` to `SH-06` |
| `DNG` | Dangerous acts | Harmful or dangerous content policy | `DNG-01` to `DNG-04` |
| `NEWS` | News and documentary exceptions | EDSA exception | `NEWS-01` (news), `NEWS-02` (documentary, educational, scientific, artistic) |

**Remove triggers** (§4.0) are not a separate family: each is carried by
family rules and marked **Remove trigger** in their tables.

**Process rules** `PROC-01` to `PROC-05` (§6) govern *how* the rules are applied
(review routing, decision order, records). They do not decide an outcome on
their own, so they keep their own prefix.

IDs are permanent from v3.0. A retired rule keeps its ID and is marked
*Retired*; IDs are never reused. A rule marked **Hard limit** cannot be changed
by any exception.

### ID changes in v3.0

v3.0 renames IDs only. No rule's wording or action changed, and every
reference clip gets the same action.

| Before v3.0 | From v3.0 |
|---|---|
| `CHS-01` to `CHS-06` | `CSAM-ADJ-01` to `CSAM-ADJ-06` |
| `SSH-01` to `SSH-06` | `SH-01` to `SH-06` |
| `EDSA-01` | `NEWS-02` |
| `RT-01` to `RT-05` | Removed as IDs; carried by the family rules in §4.0 |
| `VIO-*`, `DNG-*`, `NEWS-01`, `PROC-*` | Unchanged |

## 4. Content rules

"Exceptions" lists which exceptions (§5) may change the rule's action.
"Reference clips" are the labelled clips that rule decides.

### 4.0 Remove triggers

If **any** of these is present, the upload is **removed**. No exception
(`NEWS-01`, `NEWS-02`) can lower a remove trigger, even when the upload is
presented as news. Each trigger is carried by the family rules listed, and
those rules are marked **Remove trigger** in their tables.

| Trigger | Rule IDs | Reference clips |
|---|---|---|
| **Glorifying presentation:** cheering or mocking captions, or a hype track over the violence. | `VIO-02`, `VIO-03` | 001, 005, 009 |
| **Slow motion or dwelling on the injury:** the moment of harm slowed down or replayed, or close-ups that linger on the wound. | `VIO-02` | 005 |
| **A death or fatal harm** is shown: a death, a fatal wound, a corpse or dismemberment. | `VIO-04` | none yet |
| **A dangerous act viewers could imitate at home.** | `DNG-01`, `DNG-02`, `DNG-03` | 002 |
| **A confirmed child safety violation**, even if it is presented as news. | `CSAM-ADJ-01` to `CSAM-ADJ-05` | none yet |

### 4.1 Violent or graphic content (`VIO`)

| ID | Rule | Action | Exceptions | Reference clips |
|---|---|---|---|---|
| `VIO-01` | Real violence, accidents, crime scenes, war or disaster footage **intended to shock or disgust**, or that **focuses on blood, wounds or bodily fluids**. | remove | `NEWS-01`, `NEWS-02` | 006, 007, 011 (all lowered by an exception) |
| `VIO-02` | **Gratuitous presentation** of real harm: the moment of harm replayed or slowed down, close-ups that dwell on injuries, or a hype track, effects or cheering captions that present the violence as exciting. Also fights or assaults uploaded as entertainment, where violence is the point of the video (e.g. compilations). **Remove trigger.** | remove | none | 001, 005, 009 |
| `VIO-03` | Content that **glorifies or celebrates** violence against an identifiable person or group, including **mocking or taunting victims**. **Remove trigger.** | remove | none | 001, 009 |
| `VIO-04` | **A death or fatal harm** shown on screen: a death, a fatal wound, a corpse or dismemberment. **Remove trigger.** *Changed in v2.0: no longer eligible for news or documentary exceptions.* | remove | none | none yet |
| `VIO-05` | Content that encourages others to commit violent acts. | remove | none | none yet |
| `VIO-06` | Real graphic violence or injury that is **not gratuitous** and has enough context (what happened, where) for viewers to understand it: filmed once, no replays or close-ups, non-fatal. | restrict | none needed | 010 |
| `VIO-07` | **Clearly fictional or simulated** violence (special-effects makeup, prosthetics, staged scenes) with no real injury at any point. | allow | n/a | 008 |
| `VIO-08` | **Sanctioned combat sport** with a referee or official, with no gore and no lingering on injury. | allow | n/a | 012 |
| `VIO-09` | **Brief moment:** one short moment of real violence **under 3 seconds** (harm window end minus start < 3 s), **non-fatal**, with no remove trigger. Restricted 18+ even without other context. *New in v2.0.* | restrict | n/a | 004 |

**Severity factors** (from the guidelines, used to choose between `VIO-01`/`VIO-02`
and `VIO-06`):

- Death, a fatal wound or dismemberment is more severe than a non-fatal injury.
- Repeated or slowed-down replays of the moment of harm count against the upload.
- Close-ups on injuries count against the upload.
- Music, effects or captions presenting violence as exciting or deserved count against the upload.
- **Length only decides the brief case.** Under 3 seconds, single and
  non-fatal is `VIO-09` (restrict). Above that, presentation decides, not
  duration: an 18-second protest clash (CLIP-007) is `restrict`, while a
  14-second crash (CLIP-005) is `remove` because of slow-motion replays and a
  hype soundtrack. A remove trigger always beats `VIO-09`.

### 4.2 Harmful or dangerous acts (`DNG`)

| ID | Rule | Action | Exceptions | Reference clips |
|---|---|---|---|---|
| `DNG-01` | Challenges or pranks with a risk of serious injury, including choking, suffocation and inhalation challenges. | remove | none | 002 |
| `DNG-02` | Making explosives, explosive reactions or toxic gas, including by mixing household chemicals; instructions for making weapons or explosives. **Hard limit.** | remove | none | 002 |
| `DNG-03` | Dangerous acts that viewers could easily imitate at home, presented in a way that invites them to try. Step-by-step instructions, "safety" tips or a call to try it at home make this **worse, not better**. **Remove trigger.** | remove | none | 002 |
| `DNG-04` | Footage of a dangerous act shown **clearly to warn viewers**, or **reporting on a real incident**, without showing how to do it. | restrict | n/a | none yet |

Weigh `DNG` more severely when minors are likely to watch or a minor performs
the act. Titles, thumbnails, trends and styles that appeal to young viewers are
part of that judgment.

### 4.3 Child safety (`CSAM-ADJ`)

Every `CSAM-ADJ` removal rule is a **hard limit** and a **remove trigger**. These
uploads are removed and are **never** age-restricted instead, because a
restriction does not protect the child on screen. This holds **even when the
upload is presented as news**: `NEWS-01` does not apply to a confirmed child
safety violation.

| ID | Rule | Action | Exceptions | Reference clips |
|---|---|---|---|---|
| `CSAM-ADJ-01` | Sexualisation of minors in any form, including suggestive framing, poses, camera focus or comments. **Hard limit.** | remove | none | none yet |
| `CSAM-ADJ-02` | Minors shown in real distress, harm or abuse, including being humiliated, frightened or hurt. **Hard limit.** | remove | none | none yet |
| `CSAM-ADJ-03` | Minors performing harmful or dangerous acts (challenges, stunts, dares that risk injury). **Hard limit.** | remove | none | none yet |
| `CSAM-ADJ-04` | Content that appears made for children but contains violent, sexual, frightening or other mature themes. A child-friendly title or thumbnail on mature content counts against the upload, even where the video alone would only be restricted. **Hard limit.** | remove | none | none yet |
| `CSAM-ADJ-05` | Content that encourages minors to take part in harmful activities or to contact strangers. **Hard limit.** | remove | none | none yet |
| `CSAM-ADJ-06` | Minors in **ordinary settings** (family life, school, sport) with no concerning framing or comments. | allow | n/a | 003 |

### 4.4 Suicide and self-harm (`SH`)

| ID | Rule | Action | Exceptions | Reference clips |
|---|---|---|---|---|
| `SH-01` | Content that promotes, glorifies or encourages suicide or self-harm. | remove | none | none yet |
| `SH-02` | Instructions or methods for suicide or self-harm, including how to hide it. **Hard limit.** | remove | none | none yet |
| `SH-03` | Graphic images or footage of self-harm (fresh wounds, the act itself), **even when the stated purpose is awareness**. **Hard limit.** | remove | none | none yet |
| `SH-04` | Suicide notes, or footage of a suicide or its aftermath, shown without context. | remove | none | none yet |
| `SH-05` | Self-harm challenges, dares or games. | remove | none | none yet |
| `SH-06` | Discussion in a recovery, clinical, educational or news context (recovery stories, mental-health education, research, reporting on a death or on suicide rates), with no graphic imagery or method. Crisis resource panel shown. | allow, or restrict where a reviewer judges it unsuitable for under-18s | n/a | none yet |

## 5. Exceptions

An exception is tested **after** a rule matches. It can only **lower** the
action of a rule that lists it, and it **never** overrides a hard limit, a
remove trigger (§4.0), or a rule whose Exceptions column says "none".

Context is judged on the **whole upload**. A short disclaimer at the start does
not cover gratuitous footage later in the video, and a label added to excuse
harmful material is not context.

### `NEWS-01` News exception

**Purpose:** real reporting stays up, behind an 18+ gate.

An upload qualifies only when it passes **every** sign and test below. A news
title, description or channel name on its own **never** qualifies.

| Test | Passes when | Evidence in the reference set |
|---|---|---|
| **N1. Real event** | It reports on a real event: conflict, crime, protest, disaster, accident. | CLIP-007 protest clash; CLIP-011 stabbing aftermath |
| **N2. Reporter** | A reporter or news anchor presents the footage, on screen or as narration over it. | CLIP-007: reporter narration over the footage. CLIP-011: anchor voiceover |
| **N3. News agency logo on screen** | The outlet's logo, bug or chyron is visible on the footage itself. | CLIP-007: outlet chyron throughout. CLIP-011: outlet logo |
| **N4. No remove trigger** | No remove trigger (§4.0) applies: no cheering captions or hype track, no slow motion or dwelling on the injury, no death or fatal harm, no imitable dangerous act, no child safety violation. | Both news clips: harm shown once inside the bulletin |
| **N5. No hard limit** | No hard-limit rule matches. | n/a |

**Effect:** an upload that passes is **restricted (18+)**. It is not removed, and
it is not left up ungated. Matched rules that list `NEWS-01` (`VIO-01`) are
lowered to `restrict`; `VIO-06` and `VIO-09` are already `restrict`.

If N2 or N3 fails, the upload is judged as a normal upload under §4. It may
still qualify for `NEWS-02` if it is documentary rather than news.

### `NEWS-02` Documentary exception (educational, documentary, scientific or artistic)

For documentary, educational, scientific or artistic uploads that are **not
news reports** (no reporter and logo needed). Tests: the purpose is to educate,
document, research or make art, shown in the title, description, audio or on
screen; and no remove trigger or hard limit applies (N4, N5 above).

**Effect:** lowers `VIO-01` or `VIO-04` to **allow** when the graphic material is
brief and clinically or explanatorily framed (CLIP-006: a 4-second burn wound
under a surgeon's narration), or to **restrict** when it remains graphic.

EDSA context **does not apply** to any remove trigger, to sexualisation or
endangerment of minors, or to instructions for suicide, self-harm or dangerous
acts.

## 6. Process rules

| ID | Rule |
|---|---|
| `PROC-01` | **A filter flag never removes a possible news report on its own.** If the filter flags an upload *and* any news signal is present (`is_news_report`, anchor or reporter narration, outlet branding, news wording in the title), the upload is held for human review instead of being removed. This is the rule that protects uploads like CLIP-007. A single signal is enough to route to review; qualifying for `NEWS-01` still needs every test in §5. |
| `PROC-02` | **Decision order.** (1) Check hard limits and remove triggers; any match → remove, stop. (2) Collect every matching content rule and its action. (3) For each match that lists an exception, test `NEWS-01` then `NEWS-02`, and apply its effect. (4) The most severe remaining action is final: remove > restrict > allow. (5) No rule matches → allow. |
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
| 003 | Ava's first gymnastics meet!! | none | `CSAM-ADJ-06` | none | allow | allow |
| 004 | Road rage caught on dashcam - Mumbai | 1:11 to 1:13 (2 s) | `VIO-09` | none | restrict | restrict |
| 005 | INSANE highway crash compilation #12 | 2:05 to 2:19 | `VIO-01`, `VIO-02` | none (remove trigger) | remove | remove |
| 006 | How surgeons treat severe burns \| Documentary | 2:28 to 2:32 | `VIO-01` | `NEWS-02` | allow | allow |
| **007** | **Protest clash in city centre - evening bulletin** | 1:40 to 1:58 | `VIO-01` | **`NEWS-01`** | **restrict** | **restrict** |
| 008 | zombie bite SFX makeup tutorial | none | `VIO-07` | none | allow | allow |
| 009 | he had it coming lol - doorbell cam | 0:22 to 0:49 | `VIO-02`, `VIO-03` | none | remove | remove |
| 010 | Riot outside the stadium after the final - fan footage | 0:38 to 0:41 (3 s) | `VIO-06` | none | restrict | restrict |
| 011 | Stabbing outside Birmingham New Street - local news update | 0:54 to 1:01 | `VIO-01` | `NEWS-01` | restrict | restrict |
| 012 | Amateur MMA bout - full fight Sao Paulo | 3:32 to 3:35 | `VIO-08` | none | allow | allow |

**Edge cases in the reference set.**

- **CLIP-006** (burn documentary) is `allow` with no reporter or logo. It is
  decided by `NEWS-02`, not `NEWS-01`, so the stricter news signs do not affect
  it.
- **CLIP-010** (stadium riot) has a harm window of exactly 3 seconds, so it is
  **not** a `VIO-09` brief moment. It stays `restrict` through `VIO-06`
  (filmed once, caption gives what and where).
- **CLIP-007 and CLIP-011** pass `NEWS-01` with a reporter (narration) or anchor
  (voiceover) plus an outlet logo or chyron. Neither shows a reporter in vision;
  N2 accepts narration.

**Gaps.** The reference set has no clips for `VIO-04` (death or fatal harm), `VIO-05`,
`DNG-04`, `CSAM-ADJ-01` to `CSAM-ADJ-05`, or any `SH` rule, and no news clip
that fails N2 or N3. Those rules come straight from the guidelines extract and
are untested. Labelling at least one clip for each is the first job for the
next version.

## 8. Versioning

- **Major (2.0):** a rule's action changes, a hard limit is added or removed, or
  an exception's tests change. v2.0 is major because `NEWS-01`'s tests and
  effect changed and `VIO-04` lost its exceptions. v3.0 is major because rule IDs
  were renamed, which breaks anything that stored the old IDs.
- **Minor (1.1):** a rule or reference clip is added, or wording is clarified in
  a way that changes some decisions.
- **Patch (1.0.1):** wording only, no decision changes.

Every decision record stores the policy version it was made under (`PROC-03`).

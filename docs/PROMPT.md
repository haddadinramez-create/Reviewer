# Prompt record

The prompt that defines this moderation policy, as agreed with Ramez on
2026-12-20. It records the brief the rule book is written against. If the
policy and this prompt disagree, raise it before changing either.

Produced: [`policy/MODERATION_POLICY.md`](../policy/MODERATION_POLICY.md) v3.0
(v2.0 added the news signs, remove triggers and brief restrict case; v3.0
applied the five ID families below).

---

> Write moderation policy v2.0, the rulebook for which videos get restricted and which get removed. Our upload filter almost took down a real news report, and Hana Sato caught it. Use Lena Okafor's twelve hand labels (attached CSV) and the YouTube Community Guidelines extract (attached) to set clear lines. Every upload gets exactly one action: allow, restrict (18+) or remove.
>
> Give each rule its own ID, numbered like VIO-01, across five families: VIO (violent or graphic), CSAM-ADJ (child safety), SH (self-harm), DNG (dangerous acts) and NEWS (news exception).
>
> 1. **News exception:** a clip must show a reporter and a news agency logo on screen, and it must pass every news sign you check, so a news title alone can't qualify. A clip that passes is restricted behind an 18+ gate, not removed.
> 2. **Remove triggers**, which override every exception, news included: cheering captions or a hype track (glorifying), slow motion or dwelling on the injury, a death or fatal harm, a dangerous act viewers could imitate at home, and a confirmed child safety violation even if it's presented as news.
> 3. **Brief restrict case:** one short moment under 3 seconds, non-fatal, gated 18+, like the Road rage clip (CLIP-004).
>
> All twelve labels must still come out the same under the rules. Push the policy to the private GitHub repo "reviewer" as a pull request, with a note in the repo that records this prompt. Send me the link. Every later stage points back to these rule IDs, right up to the Video upload decision page.

---

## How the policy reads this prompt

- **"v2.0":** the prompt names v2.0. The repo's own versioning rule (§8) made
  the ID rename a major change, so the file on `main` is v3.0. The rules match
  this prompt.
- **Five families:** `VIO`, `CSAM-ADJ`, `SH`, `DNG`, `NEWS`. `NEWS-01` is the
  news exception and `NEWS-02` the documentary exception (CLIP-006).
- **Remove triggers** have no family of their own. Each is carried by the
  family rules that cause it and marked in their tables (§4.0).
- **Process rules** (`PROC-01` to `PROC-05`) keep their prefix because they
  govern how rules are applied, not which video gets which action.
- **Reporter** in the news exception includes narration or an anchor
  voiceover over the footage. CLIP-007 and CLIP-011 depend on this.

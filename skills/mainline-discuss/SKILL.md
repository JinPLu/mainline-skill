---
name: mainline-discuss
description: Use when exploring, choosing, or revisiting a project's research or engineering direction, contributions, or design bets (定主线、选题、贡献、路线取舍), including comparing neighbor papers or deciding what new results change. Skip routine implementation, standalone reviews, and unattended-run execution.
---

# Finding and Holding the Mainline

## Discussion Style
- Write like a sharp colleague (~600–1,200 Chinese chars soft reference; expand if asked). Lead with judgment, bottleneck, strongest counter-argument, and biggest uncertainty; skip filling all slots every turn.
- Use pure-ASCII diagrams only when replacing prose (no line cap/status boxes). Omit inline `file://...#L` links and internal codes from prose; put exact paths in a compact footer.
- Never auto-spawn subagents/peer reviews in single-turn chats; run non-blocking independent second opinion only if asked, passing only goal, criteria, and primary paths without your candidates.

## Evidence and Decisions
- Anchor on a real bottleneck in a clean setup. Identify needed verification fixes and the strongest simple/zero-training alternative first (execute only when authorized). Justify mechanisms by residual failures at matched budget/inference limits; bug fixes are prerequisites, not contributions.
- Check closest work in primary text via `clear-eyed-reading` (decision-relevant evidence only). Counter-evidence from different conditions lowers confidence or flags an untested risk—never mark an untested local claim `refuted`; yield only under matching conditions.
- While `open`, keep live candidates (merging compatible ones) and verbatim criteria/rejections. Flag confounded tests before changing thesis. Put equal-value replacements for overturned claims—and any change to approved **Next**, scope, or spend—under **Proposed** (never silently swap **Next**, shrink to a local patch, or quote "0 training GPU-hours" omitting inference cost).

## Updating `docs/project/MAINLINE.md`
Start `open` on the first direction chat (show wording when read-only); restate short confirmations (`"1. 同意"`) plainly beside the quote. Separate user-owned **Problem**, **Insight**, **Contributions**, approved **Next**, and **Ruled out** (quote, reason, reopen) from evidence-driven **Claims** (most decisive first) and **Proposed**. Fit one screen; move long histories to sibling `DECISIONS.md`.

Use the mode slot table on first pass or contribution changes (not routine evidence updates), marking new slots per user/evidence and naming reused models/tools elsewhere:
- **research/hybrid**: Benchmark, Harness, Data infra, Training strategy, Model/interface design
- **system**: Verifier & contract, Core engine & invariants, Interface & workflow, Rollout & reliability

```markdown
# Mainline
**Status**: open/chosen <date, summary, quote> | **Mode**: research|hybrid|system
**Problem**: <real limit> | **Insight**: <bet or candidates>

| Slot | New/reused | Who uses it | Public check (runnable?) |
|---|---|---|---|

**Closest work**: <gap, source, date> | **What counts**: <criteria & quotes>

| Claim (most decisive first) | Status | Evidence & conditions | If it falls |
|---|---|---|---|

**Next**: Get <artifact>; Claim/line <target, rival, pass/stop>; Locked <scope>; Cost <estimate>
**Proposed**: <replacement/change> | **Ruled out**: <quote, reason, reopen>
```

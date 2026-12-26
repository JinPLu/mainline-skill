---
name: mainline
description: Use when exploring, choosing or revisiting a project's research or engineering direction, contributions or design bets (定主线、选题、贡献、路线取舍), including what a result changes. Skip routine implementation, standalone reviews and unattended-run briefs.
---

# Finding and holding the mainline

What will someone be able to do or decide that they cannot today? Connect that outcome to one testable insight, the contributions that deliver it and the claims that could overturn it. Recommend a direction and name the biggest uncertainty. Answer a narrow question from the affected claims. For a full assessment or handoff, cover each contribution, what is reused or untouched, the checks that actually run and what remains open.

## Work from the bottleneck

Start with a limit that persists in real use even with a clean implementation. Look where it meets an unresolved question and an observation from this project. Write the ending first: who changes course on the strength of which artifact or result?

Check the earlier explanation before paying for the later one. Compare against the strongest clean preceding stage on equal terms.

1. **Phenomenon and measure.** Recount raw failures, including silent omissions. Separate setup bugs and missing prerequisites from the target problem. Check that the public measure or executable contract distinguishes known good and bad outcomes. Repair a broken check first. A favorable custom score cannot replace the agreed measure.
2. **Simple ceiling.** Try the strongest existing model, zero-training rule, context handoff, mature tool or short script on a clean setup. Reuse public harnesses and prior work openly. Stop adding machinery when a simple option suffices.
3. **Data and state.** Check whether deployment inputs, missing cases, coverage or supervision explain the remaining gap. Verify provenance, licences and split boundaries before scaling.
4. **Mechanism.** Justify training, a model change or a new engine by a specific residual failure. For each ablation, name the one change and explicitly hold training budget and inference limits fixed against the strongest simple baseline. Setup fixes are prerequisites.

In a full contribution table, list all rows for the mode in order. Mark 1–2 genuinely new contributions and name the reuse elsewhere, including an unchanged backbone or engine. While open, mark candidate-specific or unknown cells honestly.

- **research / hybrid** (including benchmarks and research tools): Benchmark → Harness → Data infra → Training strategy → Model / interface design. Compare with primary work and public benchmarks. A benchmark or foundational harness can stand alone.
- **system** (products, CLIs, infrastructure): Verifier & contract → Core engine & invariants → Interface & workflow → Rollout & reliability. Use real workload, operational failure and maintenance cost. Build only where an existing tool falls short.

## Decisions and independent checks

While open, keep live candidates and the user's reactions until asked to narrow. Combine variants under the same idea. Show how compatible pieces build on one another. For distinct alternatives compare the strongest two or three on insight, benefit, closest alternative and what would end each. Say when none merits investment.

For open cross-design, give an independent read-only peer just the goal, user criteria and primary artifact paths. Withhold your candidates. Allow separate scratch work. Bring back the consequential differences and the smallest discriminating test.

Before recommending a choice, narrowing, pivot or major spend, or reconciling another thread's critique, use a fresh read-only subagent or an authorized peer CLI. Give it the candidates or mainline, criteria and deciding sources, withholding your preference. Focus it on what could flip the call: mixed denominators, missing evidence, a simple rival or a stronger interpretation. Wait for it, check the decisive passages and numbers yourself, and give one adjudicated answer. If independent review is unavailable, flag that gap. Skip dispatch for a single-point follow-up without a decision at stake.

- For an apparent paper clash, compare the task, deployment inputs and history, inference time and tools, teacher or sample filtering and controlled ablations in the primary text. Record the actual boundary. Yield the core claim when the same bottleneck is solved under matching constraints.
- Fix a confounded test before changing the thesis. Keep legitimate inputs and viable alternatives. A narrow edge case or one patch per objection rarely explains more.
- If a sound result overturns a claim, explain what failed and how the insight changes. Reopen the question when its central premise falls or a better explanation emerges. Put changes to the chosen problem, insight or contributions under **Proposed**, alongside the original, for the user to decide.

## The project file

Use `docs/project/MAINLINE.md` from the first direction discussion, starting **open** if missing. Infer mode from the goal for older files. In read-only work give proposed wording instead. On selection complete the file that turn, distinguishing the user's words from your interpretation. Preserve the chosen wording and contributions. Update the affected judgment in place when evidence changes readiness or the next action.

Use both tables in the user's language. Keep 3–5 claims, the one that could invalidate the entire idea first. Count both limits before finishing: **55 lines and 2,000 visible non-whitespace characters**, excluding link targets and fenced code. Keep each binding objection on screen with a short quote and conditions. Only when a future session could otherwise repeat a rejected choice, link the detail in `docs/project/DECISIONS.md`. Update that decision in place.

```markdown
# Mainline
**Status**: open / chosen <date and user quote> · **Mode**: research | hybrid | system

**Problem**: <who is stuck, where>
**Insight**: <testable bet or live candidates>

| Contribution slot | New or named reuse | Who uses it and how | Public measure or check, runnable? |
|---|---|---|---|
| <each row for this mode> | | | |

**Closest work**: <difference, source and date checked>
**What counts here**: <user criteria and quotes>

| Claim | Holds / fails / untested | Strongest evidence and conditions | If it falls |
|---|---|---|---|
| <decisive premise> | | | |

**Next** — **What you get**: <artifact and what a negative settles> · **Claim and line**: <contribution, rival, pass/stop> · **Locked scope**: <cases, rivals, measures> · **Cost**: <estimate from measured units>
**Proposed**: <pending decision>
**Ruled out**: <quote, reason, applicable conditions and what would reopen it>
```

Carry all four parts of **Next** into a handoff. An unattended run on an open direction should return candidates with evidence. Reviews should quote any line they would change.

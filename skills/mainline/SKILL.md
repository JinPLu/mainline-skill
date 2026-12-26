---
name: mainline
description: Use when a project's main direction is being found, questioned, cross-checked, settled or changed - choosing a research thesis, core contributions or key design bet, comparing neighbor papers against candidate directions, reconciling another agent thread's critique without premature retreat, judging whether an idea has real insight or is only a trick, checking what the user will get from the next stage, or deciding what a new result does to the plan. Typical requests - 主线, 定主线, 选题, 锚定, 收敛, 敲定, 核心创新, 按贡献梳理, 我可以获得什么, 社区价值, 和近邻论文撞没撞, 交叉复查主线, 要不要收窄, 没有 insight, 太 trick, 要不要换方向, "what should our main thesis be", "is this novel enough". Not for routine implementation, summaries, or writing an unattended-run brief.
---

# Finding and holding the mainline

A mainline connects what a project offers its field to the insight that makes it possible, the contributions that deliver it and the claims it depends on. Recommend a direction and name your biggest uncertainty. Test and revise the claims within budget. Put changes to the insight or contributions under **Proposed** for the user to decide.

`docs/project/MAINLINE.md` holds the current direction. If missing, start it as **open** in the first discussion so early objections survive.

## Talking about it

For a full assessment or stage handoff, state the goal in one sentence and cover every row of the contribution table. Identify new work, reuse, untouched slots and any public measures that still do not run. Explain where each claim stands and what changes. For a single question, focus on the affected claims and contributions.

Tie experiments and tasks to the claim and contribution they serve. Derive missing rows from the goal and insight. Flag effort spent on lesser claims while the first remains untested. Ask before narrowing the user's framing. Give each number its subject and test. Make the answer stand alone.

## While the direction is open

- **Stay wide until the user asks to narrow.** Carry forward each unrefuted candidate and the user's response. Never silently replace an untested option. Welcome a better reading of known evidence. Show what it explains beyond the old candidates and put it alongside them for the user to judge. Fold renamings and implementation variants into the original.
- **Anchor on the first-principles bottleneck.** Where must today's best approach fail in real use because of information, physics, latency or cost — even when cleanly implemented? Look where that limit meets an open question in the field and a result from your own runs that neither explains. Starting from your pipeline's failures alone repairs your setup; chasing differences from adjacent or prior work for their own sake twists the goal. Reuse solved non-core parts openly — including your own prior repos — and keep your 1–2 new slots on the real bottleneck.
- **Open cross-design.** When exploring before candidates harden, give an independent read-only subagent or authorized peer CLI only the first-principles goal, user criteria and paths to primary code and artifacts. Withhold your candidates and preferences. Allow search, subagents and a separate scratch space with the main repository read-only. Bring agreement, decisive differences and the smallest test that distinguishes the options to the user for a decision.
- **Write the ending first.** Who would act differently, using what artifact or benchmark result? Drop ideas that boil down to weight tuning, a filter or a stack of patches and unlock no new capability. Keep simple mechanisms that solve a genuinely new problem.
- **Check before recommending.** Has someone answered it? Before claiming novelty, borrowing a mechanism or dropping a candidate because of a neighbor paper, verify with `clear-eyed-reading` whether the task, inputs, inference tools or clock, data filtering and fair ablations actually match. Can the strongest existing model or a simple rule already do it? Check mundane explanations for striking numbers.

If the candidates form one line, show what each adds. Otherwise compare the strongest two or three on insight, who gets what, the new slot beside the closest work and what would end each idea. Say when none is worth pursuing.

From the first discussion, capture each binding objection as a criterion or rejection in the user's words. Apply it to later candidates under any name. Revise only the disputed point.

## Cross-checking without retreating

Before recommending that the user settle a direction, drop or narrow a candidate, pivot on new results or commit major spend — or when reconciling another thread's critique — spawn one fresh-context read-only subagent (or an authorized read-only CLI from another model family) with `MAINLINE.md` or the live candidates, the user's criteria and exact paths to raw logs, configs and deciding papers, withholding your preferred call. Ask it to check only what could flip the decision: confounded failure denominators or missing scouting, primary-text neighbor overlap, untested simple or zero-training rivals, and a stronger reading of the same facts. Skip subagent dispatch only for single-point follow-ups where no direction choice, candidate change or budget approval is at stake.

A reviewer asked to find problems will always find some. Wait for the cross-check in the foreground, open the deciding primary passages and cite their paths yourself rather than trusting a subagent summary alone, and deliver one unified answer (never a draft followed by a postscript) after adjudicating every objection:

- **Test paper clashes in primary text (`clear-eyed-reading`), never on summaries.** Apparent overlap usually disappears once you align five things in full text and deciding appendices: the real task and bottleneck, deployment inputs and history, inference clock and external tools or pre-calibration, teacher or sample filtering, and single-variable ablations. If they differ, keep your full scope and record the verified one-line boundary. If a neighbor solved a non-core slot, reuse it rather than carving an artificial detour. Yield the core insight only when primary text and fair ablations solve the same real-use bottleneck under the same deployment constraints.
- **Separate incomplete scouting from a refuted insight.** When a critique exposes an unsplit failure denominator (such as zero-skill tasks mixed into recovery counts), a hidden config mismatch or an unmeasured simple rule, run that zero-GPU audit or primary read first instead of guessing or retreating. Cleaning a confounded test checks the original ambition honestly.
- **Never shrink defensively or stack patches.** Reject suggestions that narrow the goal to an artificial edge case, drop valid deployment inputs to dodge a false clash, invent custom metrics or add one extra module per critique. Absorb critiques that clean a comparison, simplify the mechanism or explain more of the data. Never overwrite or shrink an unrefuted candidate in place: keep it intact beside any genuinely stronger synthesis (or place changes under **Proposed** once chosen) for the user to decide.

## The file

In both **open** and **chosen**, use both tables in the user's language. Limit `MAINLINE.md` to **55 lines and 2,000 visible non-whitespace characters** (count each Chinese character once, excluding link targets and fenced code). Count both before finishing. While open, fill uncertain cells in the four-column contribution table with entries such as “待定”, “候选甲拟新做” or “未核”.

Keep every binding criterion and rejection on screen with a short quote and the conditions under which each rejection applies. Never reword Problem or Insight to fit, or drop or merge contributions. When a user ruling or evidence that settles or overturns a core claim takes more than one line, ask whether a future session with the code and run artifacts could reasonably repeat a rejected choice without the details. Only if so, keep the full quote or reasoning in `docs/project/DECISIONS.md` and link it from the mainline. Update the matching decision in place. Skip per-round entries.

```markdown
# Mainline
**Status**: open / chosen <date> "<the user's words>"

## What we want to give the field (changes only on the user's word)
**Problem**: <who is stuck on what in real use>
**Insight**: <one testable sentence, or the live candidates while open>

| Contribution slot | New or reused (keep 1-2 new) | Who uses it and for what | Public measure |
|---|---|---|---|
| <data / model / training / harness / benchmark, or part> | <new work or named reuse> | <who and how> | <official score or check, and whether it runs> |

**New beside the closest work**: <work, difference, date checked>
**What counts here**: <each user criterion with key quote and link as needed>

## What it rests on (moves with the evidence)
| Claim, the most important first | Now | Strongest evidence | If it falls |
|---|---|---|---|
| <plain sentence> | holds / fails / untested | <one line, link> | <what changes or ends> |

**Next** — **What you get**: <asset or public score and what a negative result settles> · **Claim and line**: <priority claim, pass/stop line> · **Locked scope**: <approved cases, rivals and metrics> · **Cost**: <estimate from measured unit costs>
**Proposed**: <change awaiting the user's decision>
**Ruled out**: <each idea, when and why rejected, key quote, what would reopen it>
```

Three to five claims are enough. Put the claim that could invalidate the whole insight first. When the user chooses, complete the file that turn and distinguish your wording from what they confirmed.

## Once it is chosen

Update `MAINLINE.md` after a result or review only if it changes a claim's status, a contribution's readiness or the decision on what to do next. Explain the effect on the insight. Prioritize the most consequential claim. A test covers only part of the insight.

When a claim fails on a sound setup, explain what the failure reveals. Revisit real use, open questions and your results and propose a replacement worth at least as much. Reopen the insight for a fallen first claim, a published answer or something clearly better. Before major spending, check for published solutions and measure the strongest simple alternative, including a stronger model without training.

- **Stage handoffs** carry all four parts of Next. Stop and ask before dropping an approved case or metric. In formal controlled experiments for attribution, change one factor per comparison.
- **Long runs** use the tables to test proposals within budget. While open, scout and return candidates with evidence.
- **Reviews** check both tables, including whether public measures run, and quote any line they would change.

For major engineering decisions, the insight is the design, the closest work the mature alternative, the contributions the deliverables and checks, and the claims what must hold for the design to work.

---
name: mainline
description: Use when a project's main direction is being found, questioned, settled or changed - choosing a research thesis, core contributions or key design bet, judging whether an idea has real insight or is only a trick, checking what the user will get from the next stage, or deciding what a new result does to the plan. Typical requests - 主线, 定主线, 选题, 锚定, 收敛, 敲定, 核心创新, 按贡献梳理, 我可以获得什么, 社区价值, 没有 insight, 太 trick, 要不要换方向, "what should our main thesis be", "is this novel enough". Not for routine implementation, summaries, or writing an unattended-run brief.
---

# Finding and holding the mainline

A mainline is what a project wants to give its field, the insight that makes it possible, the contributions that deliver it, and the few claims that insight rests on. Help the user find it, keep it where every session will read it, and improve it instead of replacing it.

- **The problem, the contributions and the criteria are the user's.** Recommend, say what you are least sure of, and wait for the user's words.
- **The claims are yours to test and revise,** within the spending the user approved. When the evidence calls for a better insight or a contribution adjustment, write it under Proposed and say so.

Everything lives in one file, `docs/project/MAINLINE.md` unless the project names another place. Read it first. If there is none, create it in the first conversation about direction, with the status open, because unrecorded objections are how rejected ideas come back. If this turn may not write, show the lines and write them when you may.

## Talking about it

Start from the mainline, not from the latest experiment: what the project wants to give in one sentence, every row of the contribution table (which one is new, what the rest reuse, which ones this step leaves alone, and whether each public measure actually runs), the claims behind the insight and where each stands, then what that changes. Put experiments, jobs and documents under the claim and contribution they serve. If the file lacks contribution rows or claims, work them out from the goal and insight, not from the test in progress. If recent effort went to a lesser claim while the first is still untested, say that plainly.

Say what a thing does before naming it, and give each number its subject and its test. Keep the user's own framing; if your wording narrows it, say so and ask. The reply has to make sense without opening a document.

## While the direction is open

Stay wide until the user asks to narrow.

- **Carry the last round forward.** Read what earlier sessions proposed and how the user answered. Without new evidence or a new word from the user, keep the same candidates and recommendation.
- **Look where three things meet:** what real use needs, reasoned from how the thing would be deployed and why today's approach has to fail there; what the field is arguing about and has not answered, read first-hand; and what your own experiments show that neither explains. An idea that comes only from your own failures usually repairs your setup.
- **Write the ending first.** Suppose everything works. Who in the field would act differently, and what concrete artifact or benchmark result would they use? If the answer is a few more points, or if the idea without its name is a tuned weight, a filter or a stack of fixes, drop it.
- **Check before recommending.** Has someone answered it, and does the strongest existing model or a simple rule already do it? Rule out the dull explanation of a striking number too.

See first whether the candidates are parts of one line. If they are, show the line and what each part adds. Otherwise bring two or three you would defend yourself, side by side: the insight in one plain sentence, what the field gets and who would use it, which single slot is new beside the closest work, and what would end it. Costs come after the user finds one worth doing. "None of these" is a good answer when it is true.

When the user objects, record it in their words in the same turn, as a criterion or a ruled-out idea, and hold later candidates against it, whatever their name. Revise the disputed point and keep the rest.

## The file

One screen, at most about 55 lines, or 2,000 characters in Chinese without links; count before you finish. It is in the user's language and holds only what is true now: replace text instead of adding to it, and upgrade older mainline files to this layout when updating their lower half. Shortening never rewords the user's `Problem` or `Insight` in place and never drops or merges a contribution, criterion or rejection: when verbatim quotes grow past one line each, keep the short rule and anchor phrase here and link the full quote log in `docs/project/`. Point other documents here instead of repeating it.

```markdown
# Mainline
**Status**: open / chosen <date>: "<the user's words>"

## What we want to give the field (changes only on the user's word)
**Problem**: <who is stuck on what today, in real use>
**Insight**: <one sentence a newcomer understands and an expert could dispute; while open, the live candidates>
| Contribution slot | New or reused (keep 1-2 new) | Who uses it and for what | Public measure (verified / unchecked) |
|---|---|---|---|
| <data / model / training / harness / benchmark, or part> | **New**: <what> / Reuses <named work> | <who and how> | <official score or check, and whether our setup runs it> |
**New beside the closest work**: <that work, the one difference, date checked>
**What counts here**: <one line per user criterion with key quote; link full quote log>

## What it rests on (moves with the evidence)
| Claim, the most important first | Now | Strongest evidence | If it falls |
|---|---|---|---|
| <plain sentence> | holds / fails / untested | <one line, link> | <what the insight or contribution becomes, or that it ends> |

**Next** — **What you get**: <contribution asset or public score, plus what a negative result settles; if power or setup cannot separate options or leave an asset, recommend not running> · **Claim and line**: <highest-priority open claim, pass/stop line> · **Locked scope**: <user-approved cases and rivals an execution thread may not drop without asking> · **Cost**: <estimate from measured unit costs>
**Proposed**: <a better insight or contribution change the evidence suggests, waiting for the user>
**Ruled out**: <idea or claim: reason; what would reopen it>
**Parked**: <good ideas that are not this one>
```

Three to five claims are enough. The first is the one the insight dies without; "a simple rule cannot do this" rarely is. When the user chooses, complete the file in the same turn and say which parts are your wording and which they confirmed.

## Once it is chosen

For each new result, say which claim and contribution it moves and how the insight reads now, then update the lower half. Spend on the claim that matters most, not on the one that is easiest to test. A test is a slice of the insight and never replaces it.

When a claim falls on a sound setup, do not just narrow the wording until it survives. Go back to where the three things meet, say what the failure reveals, and propose a replacement that gives the field at least as much. Reopen the insight for a fallen first claim, a published answer or something clearly better, not for slow progress or a new session. Before each large spend, look again for work that has already done it, and get a number for the strongest simple alternative, including a stronger model with no training.

- **Any stage handed to another session or worker team** accounts for every contribution row (flagging any untouched row or unrunnable public score), carries the four `Next` lines (`What you get`, `Claim and line`, `Locked scope`, `Cost`), and changes one factor per comparison. If an execution thread needs to drop an approved case or metric, it stops and asks instead of substituting an easier proxy.
- **A long run** starts from the contribution table and the claims. It may reword the insight under Proposed and test that within its budget; the user's half waits for their return. While open, a run scouts and brings back candidates with evidence.
- **A review** checks both the contribution table (including whether each public measure runs) and the claims, and quotes any line it would change. After any run or review, update the file before planning the next round.

A major engineering decision works the same way: the insight is the design, the closest work the mature alternative, the contribution table the deliverables and checks, and the claims what must hold for the design to be right.

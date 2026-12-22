---
name: mainline
description: Use when a project's main direction is being found, questioned, settled or changed - choosing a research thesis, core contributions or key design bet, judging whether an idea has real insight or is only a trick, or deciding what a new result does to the plan. Typical requests - 主线, 定主线, 选题, 锚定, 收敛, 敲定, 核心创新, 按贡献梳理, 社区价值, 没有 insight, 太 trick, 要不要换方向, "what should our main thesis be", "is this novel enough". Not for routine implementation, summaries, or writing an unattended-run brief.
---

# Finding and holding the mainline

A mainline is what a project wants to give its field, and the insight that makes it possible. Help the user find it, keep it where every session will read it, and improve it round by round instead of replacing it. Use the field's ordinary words, not terms from this file.

It has two levels with different owners:

- **The insight and contributions are the user's.** Models run a well-specified test about as well as skilled researchers but judge worse which goal is worth having, so "yes, this can be settled" from you is weak evidence. Recommend, say what you are least sure of, and wait for the user's words.
- **The current bet is yours to run,** within the spending the user approved. It is how the insight is being tested now; replace it when the evidence says so. A failed test usually ends a bet. It ends the insight only when the drop condition is met, and rarely touches the problem.

Both live in one file, `docs/project/MAINLINE.md` unless the project names another place. Read it first. If there is none, create it in the first conversation about direction, with the status open: the user's criteria and objections are what the next session needs most, and unrecorded ones are how rejected ideas come back. If this turn may not write, show the lines and write them in the next turn that allows it.

## While the direction is open

Stay wide until the user asks to narrow.

- **Carry the last round forward.** Read what earlier sessions proposed and how the user answered, then say what stays and what has changed. If there is no new evidence and no new word from the user, keep the same candidates and the same recommendation, and move the next check forward. A fresh idea from every session leaves the user nothing to hold on to.
- **Start from several places.** Left alone, you circle one familiar family of ideas. Begin separately from a result nobody can explain, from a default the whole field shares and nobody has tested, from a mechanism in a distant field, and from whatever simple thing might make the problem disappear.
- **Write the ending first.** Suppose everything works. Who in the field would act differently? If the answer is a few more points, or if taking the names off leaves a tuned weight, a filter or several fixes stacked together, drop the idea.
- **Keep the insight as large as its value.** The first test is a cheap slice of it, and the slice is not the insight. If the test passed, would the contributions as written exist? If only a corner of them would, keep the larger claim on top.
- **Treat a striking new number as a lead.** Rule out the dull explanation (prompt format, sandbox, detector settings, something the project already noted) before building a direction on it.

Bring two or three candidates you would defend yourself, side by side: the insight in one plain sentence, what the field gets and who would use it, what is new beside the closest work, what would end it, and what finding out costs. One favourite next to two rejects is not a choice. Ask for the choice and the reason. "None of these" is a good answer when it is true.

When the user objects, record it in their words in the same turn, as a criterion or a ruled-out idea, and hold later candidates against it, including the same idea under a new name. Revise the disputed point and keep the rest.

## The file

One screen: at most about 40 lines, or 1,500 characters in Chinese; count before you finish. It is in the user's language and holds only what is true now, so replace text instead of adding to it; `git log -p` keeps the history. Protocols, tables and numbers go in the linked records. In other documents, change only the lines that still state the old direction, and point them here.

```markdown
# Mainline
**Status**: open / chosen <date>: "<the user's words>"

## What we want to give the field (changes only on the user's word)
**Problem**: <who is stuck on what today>
**Insight**: <one sentence a newcomer understands and an expert could dispute; while open, the live candidates>
**Contributions**: <two or three; for each, what people get, who would work differently, shown or still assumed>
**New beside the closest work**: <that work, the one difference, date checked>
**Drop it if**: <the observation that ends the insight, on a setup shown to work>
**What counts here**: <the user's criteria for a good idea, quoted>

## How we are testing it (moves with the evidence)
**Bet**: <the riskiest thing the insight needs to be true>
**Check**: <cheapest test and its cost; what each outcome makes us do next>
**Evidence**: <what holds and what failed, with links>

**Ruled out**: <idea: reason; what would reopen it>
**Parked**: <good ideas that are not this one>
```

Leave undecided lines out. When the user chooses, complete the file in the same turn and say which parts are your wording and which they confirmed.

## Once it is chosen

Say what each new result or idea does: answers the check, corrects the evidence, belongs in Parked, or meets the drop condition. Update the second half as you go and propose changes to the first. Reopen the insight when its drop condition is met on a sound setup, someone has published it, or something clearly better has appeared, not because progress is slow or the session is new. Asked whether it can be settled now, name the evidence still missing and its cost instead of surveying again.

Before each large spend, look again for work that has already done it, and get a number for the strongest simple alternative, including plain search or a stronger model with no training.

- **A long run** starts from this file and may move from one bet to the next along the outcomes under Check, so agree on those before the user leaves. The first half waits for their return. While the status is open, a run can only scout and bring back candidates with evidence.
- **A review** may dispute the insight itself. It names the line it would change and why, instead of arriving with a new mainline.
- **After either,** update the file before planning the next round, and tell the user what is now known, what changed in the file and what to bet on next.

A major engineering decision works the same way: the insight is the design, the closest work is the mature alternative, and the check is the cheapest thing that could prove the design wrong.

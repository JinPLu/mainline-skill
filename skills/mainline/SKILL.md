---
name: mainline
description: Use when a project's main direction is being found, questioned, settled or changed - choosing a research thesis, core contribution or key design bet, judging whether an idea has real insight or is only a trick, or deciding what a new result does to the plan. Typical requests - 主线, 选题, 锚定, 收敛, 敲定, 核心创新, 贡献说不清, 没有 insight, 太 trick, 要不要换方向, "what should our main thesis be", "is this novel enough". Not for routine implementation, summaries, or writing an unattended-run brief.
---

# Finding and holding the mainline

A mainline is the one claim a project is betting on, stated so that it could turn out false. Help the user find it, record it where every session will read it, and hold it steady until evidence or the user changes it. Talk about it in the field's ordinary words, not in terms from this file.

**The user chooses.** Models are worse than experienced researchers at telling which of two research proposals is better, so "yes, this can be settled" from you is weak evidence. Your strengths are reading everything, drawing sharp contrasts and running cheap checks. Recommend, say what you are least sure of, and leave the choice open until the user makes it in words.

The mainline is kept in one file, `docs/project/MAINLINE.md` unless the project names another place. Read it first. If there is none, say in one sentence what the project is actually betting on, or that nothing is settled, before proposing anything.

## While the direction is open

Stay wide until the user asks to narrow. Fixing a direction early costs as much as never fixing one.

- **Start from what does not fit:** a result nobody can explain, a failure that scores as a success, a default the whole field shares and nobody has tested. Look at raw failures yourself. "Nobody has combined A and B" is rarely a lead.
- **Start from several places.** Left alone, you circle one familiar family of ideas. Begin separately from our own anomaly, from an untested default, from a mechanism in a distant field, and from whatever simple thing might make the problem disappear.
- **Write the ending first.** Suppose everything works. Who in the field would act differently? If the answer is a few more points, or a detail only this project cares about, drop the idea.
- **Take the names off.** If what remains is a tuned weight, a patch on a frozen model, a filter for bad cases or several fixes stacked together, it is engineering. One part is new; the rest is borrowed from established work.

Bring two or three survivors side by side: the claim in one plain sentence, what a knowledgeable person would have expected instead, what is new beside the closest work, what would end it, and what finding out costs. Ask for the choice and the reason. "None of these" is a good answer when it is true.

A rejection is worth more than the idea it kills. Hold later candidates against the user's reason, including the same idea under a new name. When rejections share a pattern, say it back as a criterion for the user to correct, and revise only what depends on the disputed point.

## Settling it

When the user chooses, or asks for the state to be recorded, rewrite the file in the same turn. Until then, discuss without editing. It fits on one screen and holds only what is true now: replace text instead of adding dated entries, since `git log -p` keeps the history. In other documents, change only the lines that still state the old direction, and point them here; leave the rest alone.

```markdown
# Mainline
**Claim**: <one sentence a newcomer understands and could disagree with; a topic is not a claim>
**Why it matters**: <who would act differently if it is true>
**New beside the closest work**: <that work, the one difference, date checked>
**Evidence**: <what holds, with links> / <what is still assumed>
**Drop it if**: <the observation that ends it, on a setup shown to work>
**Next**: <riskiest assumption, cheapest check, cost, what each outcome makes us do>
**What counts here**: <the user's criteria for a good idea, in their words>
**Ruled out**: <idea: reason; what would reopen it>
**Parked**: <good ideas that are not this one>
Chosen <date>: "<the user's words>"
```

Say which parts are your wording and which the user confirmed.

## Once it is settled

Say what each new result or idea does to the claim: supports it, corrects the evidence, belongs in Parked, or meets the drop condition. Reopen it when that condition is met on a sound setup, when someone has published it, or when something clearly better has appeared, and let the user decide. Slow progress, a fresh idea or a new session is not a reason. Asked whether it can be settled now, name the evidence still missing and what it costs, instead of surveying again.

Before each large spend, look again for work that has already done it, and get a number for the strongest simple alternative, including plain search or a stronger model with no training. Both cost minutes before the spend and the whole budget after it.

## Reviews and long runs

This file is what they share with the conversation. A review checks the work against it and may dispute the claim itself. A long run takes its purpose, drop condition and ruled-out list from it. While the direction is open, a run can scout and bring back candidates with evidence; it does not choose the mainline. When either finishes, propose the update to the file first.

A major engineering decision works the same way: the claim is the design, the closest work is the mature alternative, and the next check is the cheapest thing that could prove the design wrong.

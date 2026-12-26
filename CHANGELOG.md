# Changelog

**English** | [简体中文](CHANGELOG_ZH.md)

User-facing release notes for **Mainline (`mainline`)**, an agent skill that settles a project's direction with you and keeps every session building on it.

## [v0.6.0] — 2026-12-27

Cross-session reviews were catching real denominator bugs and missing baselines, yet they also pushed agents into defensive retreats — narrowing the thesis on an abstract match, dropping valid deployment inputs, stacking extra modules to look complex, or rewriting working harnesses just to look different from an earlier repo. Drawn from real multi-thread discussions and the official multi-agent guidelines of Anthropic, OpenAI and Google, this release builds native read-only cross-checking and anti-retreat adjudication directly into `mainline` (without adding a competing subskill).

- **Anchor on the first-principles bottleneck and reuse openly.** Start from the irreducible physical, information, latency or cost limit in real use rather than pipeline bugs or differentiating from adjacent work for its own sake. Reuse solved non-core slots openly — including your own prior repos — and keep your 1–2 new slots on the real bottleneck.
- **Foreground read-only cross-check at decision points.** Before recommending convergence, dropping or narrowing a candidate, pivoting on new results or approving major spend — or when reconciling another thread's critique — `mainline` dispatches a fresh-context read-only subagent (or authorized peer CLI) without its preferred verdict to check confounded denominators, primary-text neighbor overlap and simple zero-training rivals, waits in the foreground, verifies deciding passages itself, and delivers one unified answer.
- **Three anti-retreat gates before changing any candidate.** (1) Verify apparent paper clashes in primary text and appendices with [`clear-eyed-reading`](https://github.com/JinPLu/clear-eyed-skills) across task, inputs/history, inference clock/tools, sample filtering and single-variable ablations — never shrink on summaries; (2) separate incomplete scouting or unsplit denominators (run the zero-GPU audit first) from a refuted insight; (3) reject defensive caveats, custom metrics and patch-stacking, keeping unrefuted candidates intact side by side (or under **Proposed** once chosen) for your decision.

**How far this was tested.** `./scripts/validate.sh` (18 isolated-HOME CLI behavior tests, single-file/frontmatter and link checks) passed. Across 34 randomized natural-language blind A/B trials (zero manual slash prefixes, all 6 companion skills installed side-by-side) spanning Claude Sonnet, Claude Haiku and Codex `gpt-6.3-astra` on three adversarial fixtures (cross-thread critique reconciliation, pre-spend proactive cross-check, and unhinted anti-retreat stress with unlinked audit CSV/JSON files), fresh read-only subagent cross-checking on Claude Sonnet rose from `0/9` (v0.5.0) to `9/9` (`1/1 → 1/1` on Codex, `0/6 → 2/6` on Haiku), unhinted Sonnet rubric pass rate rose from `4.67/6` to `5.00/6` (`14/14` across Sonnet and Codex catching the unlinked zero-skill denominator split and zero-training rule baseline while rejecting all four defensive-shrinking, module-stacking and harness-rewrite traps). One foreground-wait clause added after observing a Haiku background-subagent postscript was validated structurally and not rerun in a fresh batch.

## [v0.5.0] — 2026-12-27

- **No more guessing outside papers.** Both the standing working agreements and `mainline` now load [`clear-eyed-reading`](https://github.com/JinPLu/clear-eyed-skills) (`clear-eyed-deep-reading` for full reproduction detail) whenever an external paper affects a claim, novelty boundary, baseline or candidate dismissal — checking any configured local paper knowledge base first, then opening the primary text to verify whether the task, inputs, inference tools or clock, data filtering and fair ablations actually match.
- **Broader neighbor-comparison trigger.** `mainline` also activates when comparing neighbor papers against candidate directions (e.g., asking whether new papers overlap with your direction).

**Verification.** `./scripts/validate.sh` (all 18 Python CLI behavior tests, frontmatter and link checks) passed. Live direction-discussion comparisons against v0.4.0 have not yet been measured in a multi-run replay.

## [v0.4.0] — 2026-12-26

- **Less upkeep.** Project notes change when you make a decision or evidence changes a judgment or the next step. Routine updates stay with the task and its outputs. Long rulings and evidence worth keeping can go in a linked `DECISIONS.md`.
- **More room to explore.** Untested candidates and your responses stay in view. A new interpretation can sit alongside them if it explains more of the same evidence. In open cross-design, another model starts from your goal and primary materials. You see where the two agree, what would change the choice and the smallest test that could settle it.
- **One format from the start.** Both `open` and `chosen` use a four-column contribution table and a claim table, with a maximum of 55 lines and 2,000 visible non-whitespace characters.
- **A lighter project check.** `doctor` accepts either `MAINLINE.md` or `README.md` in `docs/project/` and checks links in both when present. It warns if the mainline exceeds either limit or has fewer than two tables. Warnings alone do not block a run.

**Verification.** All 18 Python CLI behavior tests passed in isolated homes, including entry selection, link severity, both size limits and missing tables. The shell launcher passed syntax checks only. Whether the changes reduce follow-up questions in live handoffs or improve direction choices in joint exploration remains unmeasured.

## [v0.3.0] — 2026-12-26

With claims in the file, sessions stopped treating one failed test as the end of the project, yet two gaps remained in daily work. Contributions were still a single line of free text, so projects spent days before checking whether a promised public benchmark actually ran; and 1–4 hour stages handed to another session or worker team fell between this skill and [Long Run](https://github.com/JinPLu/long-run-skill), launching without saying what the user would hold at the end. Meanwhile, keeping every user quote inline pushed active mainline files to two or three screens. Existing mainline files keep working and upgrade to the new layout when their lower half is updated.

- **New: contributions by slot.** The file now lays out each part of the work (such as data, model, training, harness, and benchmark, or system parts): which one or two carry the new idea, which mature work the rest reuse, who uses each part, and whether its public measure already runs in your setup.
- **New: what you get before a stage runs.** Both `Next` in the file and the standing working agreements now state, before multi-GPU runs, paid calls, or handing a stage to another session or team, what tangible asset or public score lands (including what a negative result settles), which claim and contribution it serves, the approved scope an execution thread may not quietly shrink, and the cost. If a run lacks the power to separate options and leaves no reusable asset, the agent recommends against running it.
- **New: one screen without losing your words.** Shortening the file moves long verbatim quote history to a linked project note while keeping one short rule and key quote per criterion on the main screen, without rewording your problem or insight in place and without dropping or merging contributions.
- **New: research before agreeing or shrinking.** The standing working agreements now ask agents across all hosts to check the project's own data and open the primary text of deciding works before agreeing with, disputing, or narrowing a direction.

**How far this was tested.** Three moments from real projects where daily stage handoffs or post-run stock-taking had needed user intervention, plus one two-session anti-regression project, were replayed three times per version (24 runs in all) on Claude Opus 5.6 in isolated checkouts and graded blind twice each by Claude Sonnet 5.6. On a 4,700-character mainline file with 44 user quotes, all three runs of this version brought the file to about 1,100 Chinese characters (39–52 lines) while keeping all 44 quotes across the project notes; v0.2.0 lost 7 to 11 quotes in every run. Post-run stock-taking rose from 5.50 to 6.50 of 7 statements, and the two-session anti-regression check from 4.67 to 5.00 of 5. Across the three real moments overall, satisfaction moved from 77.1% to 82.8%: the test prompts explicitly asked what the user would get, which raised the v0.2.0 baseline and left unprompted short commands untested. Two clauses added after reading the failures — accounting for untouched contribution rows and unrunnable benchmarks during a stage handoff, and never trimming the user's problem or insight wording in place while shortening — were not rerun. Codex, Antigravity, and Cursor were not measured in the replay.

## [v0.2.0] — 2026-12-25

The first version put a large claim at the top of the file and one cheap check below it, with nothing in between. In real projects, conversations then circled around the latest check, and a failed check had no way to improve the idea. This version fills that gap. Existing mainline files keep working; nothing needs to be migrated.

- **New: the claims your idea rests on.** The file now lists three to five of them, the one the idea dies without first. Each shows whether it holds, failed, or is untested, the strongest evidence, and what happens if it falls. This replaces the single bet and its check.
- **New: answers start from the mainline.** Ask where things stand and you hear what the project wants to give, how each claim stands, and whether recent effort went to the one that matters most. Experiments come after that.
- **New: a fallen claim leads to a better idea, not a smaller one.** The agent goes back to what real use needs, what the field has not answered, and what your own results show, then proposes a replacement worth at least as much. Your wording stays until you change it.
- **Shortening the file never drops** one of your contributions, criteria, or rejections.

**How far this was tested.** Four moments from two real research projects were replayed from fresh sessions on Claude Opus 5.6, together with the matching drafts of Long Run and Clear-Eyed Review, and graded blind against statements written beforehand. For reopening a direction after a claim had failed, the old version met 6 of 8 statements and this one 7.5 of 8 (statements the two gradings disagreed on count half). That is one run per version, and the wording was adjusted between rounds on the same moments, so treat it as a hint. An earlier draft had dropped several of the user's criteria while shortening the file, which is why that rule exists. The file still runs over its one-screen target. Whether the new ideas are good is for you to judge; no real project has been carried through on this version yet. Codex, Antigravity, and Cursor have not been measured.

## [v0.1.0] — 2026-12-22

A new name and a single job. Earlier versions covered collaboration in general, loaded often, and rarely changed what agents did. This one only finds, settles, and holds a project's main direction. It was redesigned after reading real project sessions and Anthropic's published guidance on skills and research agents.

- **Breaking: renamed.** The skill is now `mainline`, the repository is `mainline-skill`, project notes live in `docs/project/`, and the markers in global instruction files have changed. Run `./install.sh uninstall all` with your old version before you update. In Cursor, delete the old block by hand.
- **New: one file for the direction.** `docs/project/MAINLINE.md` holds the insight, the contributions, the condition for dropping them, the current test, and what you ruled out. It is written from the first conversation, while the direction is still open.
- **New: two levels.** You own the insight and the contributions. The agent runs the current test and may replace it. A failed test no longer reads as a failed project.
- **New: rejections stay rejected.** Your objections are recorded in your own words, and later ideas are checked against them.
- **New: less churn.** Without new evidence or a new word from you, the candidates and the recommendation stay the same from one session to the next.
- **New: a reminder in the working agreements** asks agents to load the skill for direction questions even when you name another skill. In real sessions it was sometimes skipped; whether this line fixes that is not yet known.
- **Docs:** English and Chinese READMEs, this changelog, and contributing and security notes.

**How far this was tested.** On one made-up project, with two runs per version on Claude Opus 5.6, the previous draft left no record of a rejected idea in either run and offered it again in one. This version recorded it both times and kept the same candidates in the next session. Both versions correctly kept the direction after a failed overnight run. Known gaps: the file tends to run longer than its one-screen target, and Codex, Antigravity, Cursor, and long projects have not been measured.

[v0.4.0]: https://github.com/JinPLu/mainline-skill/releases/tag/v0.4.0
[v0.3.0]: https://github.com/JinPLu/mainline-skill/releases/tag/v0.3.0
[v0.2.0]: https://github.com/JinPLu/mainline-skill/releases/tag/v0.2.0
[v0.1.0]: https://github.com/JinPLu/mainline-skill/releases/tag/v0.1.0

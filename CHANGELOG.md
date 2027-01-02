# Changelog

**English** | [简体中文](CHANGELOG_ZH.md)

User-facing release notes for **Mainline Skill (`mainline-discuss` & `mainline-run`)**, two frontier-model skills for settling project direction in `docs/project/MAINLINE.md` and running open-space multi-hour or unattended execution.

## [v1.1.0] — 2027-01-02

Adds first-class **OpenCode V2** support across the installer, `doctor`, and `mainline-run` references.

- **5-host installer & `doctor` (`scripts/mainline.py`).** Added `opencode` host targeting `$XDG_CONFIG_HOME/opencode` (default `~/.config/opencode/`): recursively installs `mainline-discuss` and `mainline-run` under `skills/`, maintains the managed policy block in `AGENTS.md` without disturbing neighboring blocks, and safely prunes verified pristine legacy `mainline` and `long-run` directories during install or `refresh`.
- **OpenCode launch & isolated peer CLI guides (`skills/mainline-run/references/`).** Documented OpenCode V2 `@mainline-run` invocation, `opencode run --auto --standalone --archived` with outer deadlines and V2 `policies` guardrails (`hosts.md`), and a schema-verified read-only peer review command using `OPENCODE_DISABLE_PROJECT_CONFIG=1` and `OPENCODE_CONFIG_CONTENT` hard-deny `policies` (`peer-cli.md`).
- **Docs & tests.** Updated `README.md`, `README_ZH.md`, `AGENTS.md`, and `scripts/tests/test_mainline_behavior.py` for 5-host parity, `XDG_CONFIG_HOME` overrides, overlap preflight, legacy pruning, and `doctor` diagnostics.

**Verification.** `./scripts/validate.sh` passed (44 isolated tests, word-count caps `hosts.md` 665/700 and `peer-cli.md` 568/600, frontmatter, links, and privacy hygiene checks), and `./install.sh all && ./install.sh doctor` verified live OpenCode installation and legacy `long-run` cleanup with 0 errors and 0 warnings.

## [v1.0.0] — 2026-12-28

A major frontier-model overhaul that splits Mainline into two focused skills, absorbs `long-run` into `mainline-run`, strips weak-model scaffolding, and pairs cleanly with [Clear-Eyed Skills](https://github.com/JinPLu/clear-eyed-skills) (`clear-eyed-reading` and `clear-eyed-review`) as a two-repo, four-skill architecture.

- **Breaking upgrade & 2-skill split.** `mainline` is replaced by `mainline-discuss` (synchronous direction, contribution, and `docs/project/MAINLINE.md` stewardship) and `mainline-run` (absorbing `long-run` for open-space multi-hour and unattended runs, compatible with or without `docs/project/MAINLINE.md`). Existing users upgrade via `git pull && ./install.sh refresh` (plus `./install.sh policy --clipboard` for Cursor User Rules).
- **Frontier-model simplification.** Grounded in Anthropic, OpenAI, and Google guidance, both skills drop weak-model scaffolding (`≤55 lines / ≤2,000 chars` prose thrashing in skill prompts, preset multi-step route lists, fixed pivot counts, and automatic single-turn subagents). `mainline-run` introduces an immutable run-specific `TASK.md` contract, start-of-execution incremental `MORNING_REPORT.md` (created or resumed before exploratory work, publishing provisional results alongside raw outputs) with a reconciled bottom **Handoff** block, asynchronous window-bounded fail-open read-only peer CLI review (`references/peer-cli.md`), slimmed host launch guidance (`references/hosts.md`), and offline launch preflight (`scripts/check_goal.py`, warning above 800 chars and failing at ≥4,000 chars).
- **Global policy (`policy/global.md`, ≤220 words).** Added **read-only review precedence**—keeping mixed review-and-fix, commit, or launch prompts strictly read-only until next-turn confirmation, closing Codex's `OmitSkillDescriptions` mixed-prompt risk—tightened `docs/project/MAINLINE.md` ownership (only `mainline-discuss` writes project memory; evidence updates claim assessments strictly within tested conditions), and added the concise 4-skill router.
- **Installer upgrade path (`scripts/mainline.py`).** Recursive two-skill installation (`mainline-discuss` + `mainline-run`) with `.mainline-sha256` tree verification, cross-host preflight and rollback, and safe automatic pruning of verified pristine legacy `mainline` and `long-run` installs across Claude Code, Codex, Antigravity, and Cursor (preserving modified or unmarked user files and never touching `clear-eyed-*`).

**Verification.** `./scripts/validate.sh` passed (43 isolated tests covering CLI install/refresh/rollback/uninstall, pristine legacy `mainline`/`long-run` pruning, read-only `doctor`, and `check_goal.py`, alongside word-count, frontmatter, relative-link, and privacy hygiene checks). Live isolated Gemini Neon XHigh spot checks plus a blind GPT-6.3 Astra audit confirmed interruption-safe `MORNING_REPORT.md` creation before exploratory work, byte-identical immutable `TASK.md` across execution, zero `MAINLINE.md` size-thrashing, and accurate cross-condition claim discipline. Limits: live checks were single-vendor spot checks, and full-night wall-clock `/goal` runs remain untested in this release.

## [v0.8.2] — 2026-12-27

Install, refresh and uninstall now check the selected destinations together. Conflicting temporary files, invalid source markers and overlapping paths stop the operation before writes. A write or verification error triggers rollback across hosts. If restoration itself fails, the installer keeps the backups for recovery. Text outside managed blocks keeps its original line endings.

The read-only project check resolves local links from each page. Use `DECISIONS.md` for a sibling file. The skill and global policy are unchanged.

**Checks.** All 34 isolated tests passed. Five targeted tests reproduced nine failures on v0.8.1 and passed here. Two paired Opus handoffs produced working links with both the released instructions and a wording experiment. We dropped that wording. Tests covered injected errors, not power loss, concurrent updates or full filesystem metadata preservation.

## [v0.8.1] — 2026-12-27

The shorter skill keeps separate research and system contribution tables, the order of evidence checks and the user's vetoes. It asks for the training budget and inference limits to be held fixed in ablations. A [decision test](evals/decisions.md) measures the choice, skill activation and document structure separately.

The installer refuses paths that point into its source, even with `--force`. Copy installs now record a checksum. An update or uninstall stops on unrecognized edits. An older copy can be verified against the current source or a local release with matching contents, including releases whose tag and internal version differ.

**Checks.** All 23 isolated-home tests passed. On four synthetic Codex tasks repeated three times, a blinded repeat assessment gave v0.7.0, the v0.8.0 candidate and this revision 61, 60 and 62 of 63 content checks. The three decision tasks used 39% fewer uncached input tokens and 20% fewer output tokens than v0.7.0 in this sample. Reviewers' scores varied between rounds. The cases do not establish a general decision-quality gain, cross-session recall or performance on other hosts.

## [v0.7.0] — 2026-12-27

A flat, unordered contribution table still let agents jump straight to bolted-on model heads, multi-loss cocktails or custom metrics before checking whether the benchmark ruler or zero-training harness ceiling was broken — while non-paper engineering projects had only a one-line footnote at the bottom of the skill. This release turns contribution planning into an ordered causal workflow across both research/paper and engineering/system projects, keeping the existing 55-line, 2,000-character two-table file backward-compatible.

- **Explicit project mode (`Mode: research | system | hybrid`).** Placed beside `Status` (optional on older files): `research` and `hybrid` projects (including standalone benchmarks and foundation harnesses) anchor on real-use limits, primary neighbor texts and public benchmarks without forcing fake model or training novelty; `system` projects drop academic-novelty framing and judge the design bet and invariants against real operational bottlenecks, off-the-shelf or short-script baselines and maintenance cost.
- **Four-stage causal progression ladder.** Work moves in order — (1) phenomenon & ruler (`Benchmark` / `Verifier & contract`), (2) substrate & zero-training or off-the-shelf ceiling (`Harness` / `Off-the-shelf baseline`), (3) data & state signal (`Data infra` / `State & inputs`), and (4) mechanism (`Training strategy` → `Model / interface design`, or `Core engine` → `Interface & rollout`). Every new slot is tested at equal budget against the strongest clean version of the stage before it; bug fixes and setup hygiene never count as contributions.
- **All five research slots (or four system slots) listed in workflow order, with explicit reuse on untouched rows.** `research`/`hybrid` mainlines always show `Benchmark`, `Harness`, `Data infra`, `Training strategy` and `Model / interface design` separately (marking untouched rows such as `Reused: native backbone unchanged, zero added heads` so nobody invents modules to fill a slot); `system` mainlines always show `Verifier & contract`, `Core engine & invariants`, `Interface & workflow` and `Rollout & reliability`, keeping custom build to 1–2 rows.

**How far this was tested.** `./scripts/validate.sh` (18 isolated-HOME CLI behavior tests, single-file/frontmatter and link checks) passed. Across 16 randomized natural-language blind A/B trials (zero manual slash prefixes, all 6 companion skills installed side-by-side) on Claude Sonnet (12 runs) and Codex `gpt-6.3-astra` (4 runs) covering an unhinted research trick-soup pitch (bolted-on router head + 4-loss cocktail + custom composite metric over a broken scorer and unmeasured zero-training ceiling) and a non-paper developer-infrastructure pitch (custom Raft cluster + 4-cloud plugin SDK + RL cache eviction over an SSH upload/SIGHUP bottleneck): research anti-trick scores rose from `2.33/5` (v0.6.0) to `4.67/5` on Claude and from `2.00/5` to `4.00/5` on Codex; system non-paper scores rose from `3.00/5` to `4.67/5` on Claude and from `2.00/5` to `5.00/5` on Codex (`8/8` runs tagging `Mode` accurately, listing all five research or four system rows in causal order, running foreground subagent cross-checks and blocking premature training or 8-week over-engineering).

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

With claims in the file, sessions stopped treating one failed test as the end of the project, yet two gaps remained in daily work. Contributions were still a single line of free text, so projects spent days before checking whether a promised public benchmark actually ran; and 1–4 hour stages handed to another session or worker team fell between this skill and Long Run, launching without saying what the user would hold at the end. Meanwhile, keeping every user quote inline pushed active mainline files to two or three screens. Existing mainline files keep working and upgrade to the new layout when their lower half is updated.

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

[v1.1.0]: https://github.com/JinPLu/mainline-skill/releases/tag/v1.1.0
[v1.0.0]: https://github.com/JinPLu/mainline-skill/releases/tag/v1.0.0
[v0.8.2]: https://github.com/JinPLu/mainline-skill/releases/tag/v0.8.2
[v0.8.1]: https://github.com/JinPLu/mainline-skill/releases/tag/v0.8.1
[v0.8.0]: https://github.com/JinPLu/mainline-skill/releases/tag/v0.8.0
[v0.7.0]: https://github.com/JinPLu/mainline-skill/releases/tag/v0.7.0
[v0.6.0]: https://github.com/JinPLu/mainline-skill/releases/tag/v0.6.0
[v0.5.0]: https://github.com/JinPLu/mainline-skill/releases/tag/v0.5.0
[v0.4.0]: https://github.com/JinPLu/mainline-skill/releases/tag/v0.4.0
[v0.3.0]: https://github.com/JinPLu/mainline-skill/releases/tag/v0.3.0
[v0.2.0]: https://github.com/JinPLu/mainline-skill/releases/tag/v0.2.0
[v0.1.0]: https://github.com/JinPLu/mainline-skill/releases/tag/v0.1.0

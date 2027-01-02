# Mainline Skill

**English** | [简体中文](README_ZH.md)

[![Release](https://img.shields.io/github/v/release/JinPLu/mainline-skill?label=Release&color=111827)](CHANGELOG.md)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Works With](https://img.shields.io/badge/Works%20with-Claude%20Code%20%C2%B7%20Codex%20%C2%B7%20Antigravity%20%C2%B7%20Cursor%20%C2%B7%20OpenCode-2563EB)](#quick-start)

**Work out what your project really wants to give, write it down, and hand off open-space multi-hour or overnight runs cleanly without weak-model scaffolding.**

This repository ships the two-skill Progress layer plus a thin standing global policy across Claude Code, Codex, Antigravity, Cursor, and OpenCode:

- **`mainline-discuss`** — synchronous direction, contribution, and trade-off discussions in sharp colleague style that settle what matters in one readable screen (`docs/project/MAINLINE.md`).
- **`mainline-run`** — open-space multi-hour and unattended execution (absorbing `long-run`), compatible with or without `docs/project/MAINLINE.md`: concise read-only pre-run alignment, an immutable run-specific `TASK.md` contract, start-of-execution incremental `MORNING_REPORT.md` delivery with a reconciled bottom **Handoff** block, asynchronous non-blocking peer CLI review, and offline launch preflight (`scripts/check_goal.py`).

## Architecture: 2 Repos × 4 Skills

Together with [**Clear-Eyed Skills**](https://github.com/JinPLu/clear-eyed-skills), this suite forms two repositories, four orthogonal skills, and one thin standing policy floor:

```text
+-------------------------------------------------------------------------------+
|  Standing Global Policy (policy/global.md, <=220 words)                       |
|  Read-only review precedence | Primary-text paper checks | 4-skill router     |
+-------------------------------------------------------------------------------+
                                        |
                   +--------------------+--------------------+
                   v                                         v
+-------------------------------------+   +-------------------------------------+
|  Progress Layer (this repo)         |   |  Verification Layer                 |
|  mainline-skill                     |   |  clear-eyed-skills                  |
|                                     |   |                                     |
|  - mainline-discuss                 |   |  - clear-eyed-reading               |
|    Settle direction & trade-offs    |   |    2-min quick read, deep read &    |
|    (sole writer of MAINLINE.md)     |   |    primary-text paper audit         |
|                                     |   |                                     |
|  - mainline-run                     |   |  - clear-eyed-review                |
|    Open-space multi-hour/overnight  |   |    Strictly read-only PR, plan,     |
|    runs (with or without MAINLINE)  |   |    budget & project audit           |
+------------------+------------------+   +------------------+------------------+
                   | read/write (discuss only)               | read-only
                   +--------------------+--------------------+
                                        v
                docs/project/MAINLINE.md  (shared project memory)
```

- Only `mainline-discuss` writes `docs/project/MAINLINE.md`; `mainline-run`, `clear-eyed-reading`, and `clear-eyed-review` treat it as read-only context (and `mainline-run` works cleanly even when a project has no `MAINLINE.md`).

## What It Does

- **Frontier-model design without weak-model scaffolding.** Grounded in Anthropic, OpenAI, and Google guidance: drops preset multi-step route lists, fixed pivot counts, forced form-filling, rigid `MAINLINE.md` line/char thrashing, and automatic single-turn subagents so strong models spend tokens on real evidence instead of ceremony.
- **You choose, the agent tests (`mainline-discuss`).** Problem, insight, contributions, approved next steps, and verbatim rejections change only on your word, while evidence updates claim assessments strictly within tested conditions. Anchors on the real bottleneck, tests the strongest simple/zero-training ceiling first, checks closest prior work in primary text via `clear-eyed-reading`, and writes like a sharp colleague.
- **Open-space execution without silent shrinkage (`mainline-run`).** Locks only the goal, unshrunk full-denominator standard, hard boundaries, and unconditional cutoff in an **immutable `TASK.md`**, leaving methods, experiment order, and evidence-driven pivots open. Creates or resumes `MORNING_REPORT.md` before exploratory work and publishes provisional results alongside raw outputs, keeping a reconciled bottom **Handoff** block so interruption is always deliverable. Includes offline preflight (`scripts/check_goal.py`, warning above 800 chars and failing at ≥4,000 chars) and host launch notes (`references/hosts.md`).
- **Strictly non-blocking peer checks.** Single-turn discussions never auto-spawn subagents. During long runs, isolated read-only peer CLI review (`references/peer-cli.md`) runs asynchronously only when available, authorized, and bounded by the remaining window; if unavailable, headless, or slow, the run skips it immediately, verifies raw files itself, and discloses the gap without blocking delivery.
- **Read-only review precedence in global policy.** Even on hosts whose initial skill catalog omits descriptions (such as Codex), the thin standing block keeps mixed "review and fix/commit/launch" prompts strictly read-only until you confirm in the next turn.

## What `docs/project/MAINLINE.md` Looks Like

Both open and chosen directions fit on one screen using two tables, moving long history to sibling `DECISIONS.md` (`doctor` softly warns if the file grows past one screen):

> **Mainline**<br>
> **Status**: chosen 2026-12-22: "Go with this. Maintainers don't need more comments, they need to know which one should stop the merge." · **Mode**: research
>
> **Problem**: Reviews produce many comments, and maintainers cannot tell which one should block a merge.<br>
> **Insight**: Many bad changes were not missed. Someone raised the right doubt, and nobody treated it as a reason to stop.
>
> | Slot | New or reused | Who uses it and for what | Public check (runnable?) |
> | --- | --- | --- | --- |
> | Benchmark | **New** samples linking concerns to revert causes | Maintainers evaluating alerts | Recall at fixed alert rate (unchecked) |
> | Harness | Reuse the public PR parser | Researchers replaying reviews | Revert rates across 40 repos (verified) |
> | Data infra | Reuse repository history | Annotators checking discussions | Event match rate (unchecked) |
> | Training strategy | Reuse off-the-shelf models | Researchers running a baseline | No training required |
> | Model / interface design | Reuse native scoring | Maintainers comparing rankings | Interface replay (unchecked) |
>
> **Closest work**: Public PR review benchmarks score comment helpfulness, not merge-blocking revert recall (checked in primary text).<br>
> **What counts here**: "I care about what really hurts maintainers, not about a clean number."
>
> | Claim (most decisive first) | Status | Evidence & conditions | If it falls |
> | --- | --- | --- | --- |
> | The doubts raised in review point at the cause of the later revert | untested | none yet | the insight ends |
> | Doubted changes get reverted more often | holds | twice as often across 40 public repos | doubts are only noise |
> | Size and repository do not explain it | untested | none yet | study large changes instead |
>
> **Next** — **Get**: 100 labeled reverts answering whether doubts match revert causes · **Claim/line**: claim 1, ≥50% match to proceed · **Locked**: logic and safety doubts included · **Cost**: two people, half a day, no GPU.
>
> **Ruled out**: naming comments only ("Can code review really shrink to naming?").

## Quick Start

Use `$mainline-discuss` / `$mainline-run` in Codex, `@mainline-discuss` / `@mainline-run` in OpenCode, or `/mainline-discuss` / `/mainline-run` in Claude Code and Antigravity for explicit selection. [Codex CLI](https://learn.chatgpt.com/docs/build-skills) omits skill descriptions from the initial catalog by default.

Requires `bash` and `python3` only.

```sh
git clone https://github.com/JinPLu/mainline-skill.git
cd mainline-skill
./install.sh claude codex    # or: agy, cursor, opencode, all
```

Example prompts:

```text
# Direction discussion
/mainline-discuss Read our notes and results, tell me what bottleneck matters most, and compare the live candidates

# Overnight open-space run (works with or without docs/project/MAINLINE.md)
/mainline-run Align on an overnight run until 07:00, lock the full-denominator check, and draft TASK.md
```

### Upgrading from `mainline` / `long-run`

The former single `mainline` skill is now split into `mainline-discuss` and `mainline-run`, and `long-run` is absorbed into `mainline-run`.

```sh
git pull && ./install.sh refresh
```

- On install or `refresh`, verified pristine legacy `mainline` and `long-run` directories (matching `.mainline-sha256`, a local release tag, `.long-run-files.json`, or a managed symlink) are pruned automatically.
- Modified or unmarked legacy directories are left untouched (and reported as warnings by `./install.sh doctor`), and sibling `clear-eyed-*` skills are never touched.
- In Cursor, also run `./install.sh policy --clipboard` and replace the marked block in `Settings → Rules → User Rules`.

### What Gets Installed

| Part | Where it goes | What it does |
| --- | --- | --- |
| [`mainline-discuss`](skills/mainline-discuss/SKILL.md) | `<host-skills>/mainline-discuss/` | Synchronous direction, contribution, and `MAINLINE.md` stewardship. |
| [`mainline-run`](skills/mainline-run/SKILL.md) | `<host-skills>/mainline-run/` | Multi-hour/unattended runs, `scripts/check_goal.py`, `references/hosts.md`, and `references/peer-cli.md`. |
| [Working agreements](policy/global.md) | Marked block in the host's global instruction file | Always on: standing invariants, read-only review precedence, and 4-skill router. |

> **Read the working agreements before installing.** They apply to every project on the host (including defaulting to Chinese). Edit [`policy/global.md`](policy/global.md) first, or copy the skill folders alone.

| Host | Name | Skill folder | Global instruction file |
| --- | --- | --- | --- |
| Claude Code | `claude` | `~/.claude/skills/` | `~/.claude/CLAUDE.md` |
| Codex | `codex` | `~/.agents/skills/` | `~/.codex/AGENTS.md` |
| Antigravity | `agy` | `~/.gemini/config/skills/` | `~/.gemini/GEMINI.md` |
| Cursor | `cursor` | `~/.cursor/skills/` | Run `./install.sh policy --clipboard`, then paste into `Settings → Rules → User Rules` |
| OpenCode | `opencode` | `~/.config/opencode/skills/` (`$XDG_CONFIG_HOME/opencode/skills/`) | `~/.config/opencode/AGENTS.md` |

The installer touches only `mainline-discuss`, `mainline-run`, verified pristine legacy `mainline` / `long-run` directories, and the block between its markers (`<!-- MAINLINE_GLOBAL_START -->` ... `<!-- MAINLINE_GLOBAL_END -->`). Targets are preflighted together with cross-host rollback on failure, and copy installs verify directory integrity with `.mainline-sha256`; use `--force` only after backing up local edits.

<details>
<summary>Update, link, check, or uninstall</summary>

```sh
git pull && ./install.sh refresh        # update installed hosts and migrate legacy mainline/long-run
./install.sh --link all                 # symlink both skills to this checkout
./install.sh doctor                     # check hosts and current project if docs/project/ exists
./install.sh doctor --project PATH      # check hosts and a specified project
./install.sh uninstall claude           # remove both skills and the marked block
```

`doctor` is strictly read-only: it checks both skills, the global policy block, any remaining legacy installs, and local Markdown links from `docs/project/MAINLINE.md` / `README.md`.

</details>

## Why You Make the Choice

Anthropic reports that frontier models can match or outperform skilled humans on well-specified experiments while [large gaps remain in choosing goals](https://www.anthropic.com/institute/recursive-self-improvement), and [automated research studies](https://alignment.anthropic.com/2026/automated-w2s-researcher/) show open exploration beats rigid preset pipelines once evaluation and boundaries are solid. Therefore you own the problem, insight, contributions, and hard boundaries, while the agent owns open exploration within them.

## More

See [What's New](CHANGELOG.md), [Clear-Eyed Skills](https://github.com/JinPLu/clear-eyed-skills), [Contributing](CONTRIBUTING.md), [Security](SECURITY.md), and [MIT License](LICENSE).

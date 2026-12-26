# Mainline Skill

**English** | [简体中文](README_ZH.md)

[![Release](https://img.shields.io/github/v/release/JinPLu/mainline-skill?label=Release&color=111827)](CHANGELOG.md)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Works With](https://img.shields.io/badge/Works%20with-Claude%20Code%20%C2%B7%20Codex%20%C2%B7%20Antigravity%20%C2%B7%20Cursor-2563EB)](#quick-start)

**Work out what your project really wants to give, write it down, and keep every AI session building on it.**

When several agents and many sessions work on one project, its direction drifts. Each new session proposes a different thesis, an idea you rejected comes back under another name, and one failed experiment is taken as a reason to start over. **Mainline (`mainline`)** is an agent skill that settles the direction with you and keeps it in one short file, `docs/project/MAINLINE.md`, which agents consult when weighing a direction.

## What It Does

- **You choose, the agent tests.** The problem, the insight and the contributions change only on your word. The agent tests the claims they rest on, within the spending you approved, and proposes a better insight when the evidence calls for one.
- **Your rejections are kept.** From the first conversation, your criteria and objections are recorded in your own words, and later ideas are checked against them.
- **You get real options.** While the direction is open, you see two or three candidates side by side: the insight in one sentence, what the field gets, what is new beside the closest work, and what would end the idea.
- **Answers start from the mainline.** Ask where things stand and you get what the project wants to give, where each contribution stands, which claims hold, failed or are untested, and what that changes, before any experiment detail.
- **Stage handoffs say what you get.** Before spending compute or handing a stage to another session or team, the agent states what asset or public score lands, which claim and contribution it serves, what scope is locked, and what it costs — or recommends not running if the setup cannot tell the options apart.
- **A failed claim leads to a better idea, not a smaller one.** The agent goes back to real use, the open questions in the field and your own results, and proposes a replacement worth at least as much, instead of trimming the wording or tuning on.
- **You can compare new interpretations.** Untested ideas and your responses stay visible alongside any new reading that explains more of the same evidence.
- **Check the evidence before investing.** Research and hybrid projects use public baselines. Systems projects start from the real workload. The file shows what is new, what you reuse and when an existing tool suffices.
- **Get an independent read on major decisions.** A reviewer checks the original evidence. The main session resolves disagreements and flags missing checks.

## What the File Looks Like

Both open and chosen directions use the same two tables within 55 lines and 2,000 visible non-whitespace characters. Here is a shortened example from a made-up project.

> **Mainline**<br>
> **Status**: chosen 2026-12-22: "Go with this. Maintainers don't need more comments, they need to know which one should stop the merge." · **Mode**: research
>
> ***What we want to give the field (changes only on the user's word)***<br>
> **Problem**: Reviews produce many comments, and maintainers cannot tell which one should block a merge.<br>
> **Insight**: Many bad changes were not missed. Someone raised the right doubt, and nobody treated it as a reason to stop.
>
> | Contribution slot | New or reused | Who uses it and for what | Public measure |
> | --- | --- | --- | --- |
> | Benchmark | **New** samples linking concerns to revert causes | Maintainers evaluating alerts | Recall at fixed alert rate (unchecked) |
> | Harness | Reuse the public PR parser | Researchers replaying reviews | Revert rates across 40 repos (verified) |
> | Data infra | Reuse repository history | Annotators checking discussions | Event match rate (unchecked) |
> | Training strategy | Reuse off-the-shelf models | Researchers running a baseline | No training required |
> | Model / interface design | Reuse native scoring | Maintainers comparing rankings | Interface replay (unchecked) |
>
> **What counts here**: "I care about what really hurts maintainers, not about a clean number."
>
> ***What it rests on (moves with the evidence)***
>
> | Claim, the most important first | Now | Strongest evidence | If it falls |
> | --- | --- | --- | --- |
> | The doubts raised in review point at the cause of the later revert | untested | none yet | the insight ends |
> | Doubted changes get reverted more often | holds | twice as often in 40 repositories | doubts are only noise |
> | Size and repository do not explain it | untested | none yet | study large changes instead |
>
> **Next** — **What you get**: 100 labeled reverts answering whether doubts match revert causes (usable either way as the benchmark seed) · **Claim and line**: claim 1, ≥50% match to proceed · **Locked scope**: logic and safety doubts included, not naming only · **Cost**: two people, half a day, no GPU.
>
> **Ruled out**: naming comments only: "Can code review really shrink to naming?"

## Quick Start

Use `$mainline` in Codex or `/mainline` in Claude Code and Antigravity for explicit selection. [Codex CLI](https://learn.chatgpt.com/docs/build-skills) includes only names and paths in the initial list by default.

You need `bash` and `python3`, with no other dependencies.

```sh
git clone https://github.com/JinPLu/mainline-skill.git
cd mainline-skill
./install.sh claude codex    # or: agy, cursor, all
```

Then talk about direction in your own words, or start a message with `/mainline` (`$mainline` in Codex):

```text
# Direction still open
/mainline Read our notes and results, tell me what we are really betting on, and give me candidates to choose from

# Many scattered discussions
/mainline Pick up the earlier rounds, organize them by contribution, and record what I rejected and why

# After an overnight run
/mainline Last night's training showed no gain. Does that change the direction or only the test?
```

### What Gets Installed

| Part | Where it goes | What it does |
| --- | --- | --- |
| [The skill](skills/mainline/SKILL.md) | The host's skill folder | Loads when a project's direction is being found, questioned, settled, or changed. |
| [Working agreements](policy/global.md) | A marked block in the host's global instruction file | Always on. Asks agents to read the mainline file before proposing a direction, and sets general working preferences. |

> **Read the working agreements before you install.** They are the maintainer's own preferences and apply to every project on the host. One of them asks agents to reply in Chinese. Edit [`policy/global.md`](policy/global.md) first, or install only the skill: `cp -R skills/mainline ~/.claude/skills/`.

| Host | Name | Skill folder | Global instruction file |
| --- | --- | --- | --- |
| Claude Code | `claude` | `~/.claude/skills/` | `~/.claude/CLAUDE.md` |
| Codex | `codex` | `~/.agents/skills/` | `~/.codex/AGENTS.md` |
| Antigravity | `agy` | `~/.gemini/config/skills/` | `~/.gemini/GEMINI.md` |
| Cursor | `cursor` | `~/.cursor/skills/` | Run `./install.sh policy --clipboard`, then paste into `Settings → Rules → User Rules` |

The installer changes only its own skill folder and the block between its markers. Copy installs save a checksum in `.mainline-sha256`. For older copies it checks the current source or the matching local Git tag. Updates and uninstall stop on local edits or an unrecognized copy. Save your changes elsewhere before using `--force` to replace the skill.

<details>
<summary>Update, link, check, or uninstall</summary>

```sh
git pull && ./install.sh refresh        # update the hosts already set up
./install.sh --link all                 # symlink the skill, so it follows this checkout
./install.sh doctor                     # check hosts and the current project if docs/project/ exists
./install.sh doctor --project PATH      # check hosts and the specified project
./install.sh uninstall claude           # remove the skill and the marked block
```

`doctor` checks local Markdown links from each existing `docs/project/` entry (`MAINLINE.md` or `README.md`). Either one suffices. Use `DECISIONS.md` as the link target for a file beside the entry. The check warns if the mainline exceeds either limit or has fewer than two tables. It makes no changes.

**Upgrading from a pre-rename checkout:** the skill, the block markers, and the project folder were all renamed. Run `./install.sh uninstall all` with the old checkout first, then update and install. In Cursor, delete the old block from User Rules by hand. Project notes now live in `docs/project/`, so move yours there.

</details>

## Works Great With

- [**Clear-Eyed Skills**](https://github.com/JinPLu/clear-eyed-skills) verify deciding neighbor papers from primary text with `clear-eyed-reading` (without flooding the mainline discussion) and review the project against the mainline file.
- [**Long Run Skill**](https://github.com/JinPLu/long-run-skill) hands a settled direction to an agent overnight, taking its purpose, drop condition, and ruled-out ideas from the file.

A typical round is `clear-eyed-deep-review` → **`mainline`** → `long-run` → review again. Each one also works on its own.

## Why You Make the Choice

Anthropic reports that Claude can match or outperform skilled humans at a well-specified experiment, while [large gaps remain in choosing goals](https://www.anthropic.com/institute/recursive-self-improvement). On [TASTE](https://alignment.anthropic.com/2026/taste/), a benchmark of 92 pairs of AI safety research proposals, the best model agreed with experienced researchers 60% of the time, against an estimated 77% for the researchers themselves. The skill therefore treats "yes, this can be settled" from a model as weak evidence and leaves the decision to you.

## More

See [What's New](CHANGELOG.md), [Contributing](CONTRIBUTING.md), [Security](SECURITY.md), and [MIT License](LICENSE).

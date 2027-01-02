# Launching on Claude Code, Codex, Antigravity, and OpenCode

Checked against official docs (2027-01-02) and local CLIs (Claude Code 2.1.354, Codex 0.179.0, agy 1.6.1, OpenCode 2.7.0). Verify installed versions before relying on a limit.

## Before Leaving

- **Permissions & power.** Goal modes do not widen permissions—pre-approve routine cluster/CLI commands first. On laptops, plug in power and prevent sleep (`caffeinate -i` on macOS).
- **Deadline & mode.** Obey the earliest of host timeout, outer window, and user cutoff. Distinguish continuous Goal/Persistent mode from single-turn calls (`agy -p`, `claude -p`, `opencode run`); without launcher-side report init and atomic updates, interruption delivery is best-effort.
- **Remote jobs.** Remote jobs wake nobody; keep a bounded local watcher exiting on completion, failure, or timeout, and log job IDs in `MORNING_REPORT.md` **Handoff**.
- **Preflight.** Check remaining quota/overage, then run from the run dir (`SKILL_DIR` = `mainline-run` path):

```sh
python3 "$SKILL_DIR/scripts/check_goal.py" --task TASK.md --goal-file goal.txt
```

[check_goal.py](../scripts/check_goal.py) also takes `--goal-text`, `--claude-goal`, and `--json`. It checks `TASK.md` readability, rejects unresolved `<placeholder>` tokens outside fences, warns >800 chars, and fails ≥4,000 chars. Even `OK` reports `activation=unverified`: verify path/deadline by eye, launch in the right worktree, and confirm live activation.

## Claude Code

Docs: [goal](https://code.claude.com/docs/en/goal), [permission modes](https://code.claude.com/docs/en/permission-modes), [unattended runs](https://code.claude.com/docs/en/best-practices#let-claude-run-without-you).

Validate a standalone line with `--claude-goal`:

```text
/goal Follow <run-dir>/TASK.md keeping <critical boundary>. End when chat shows the morning report, <acceptance output>, and review status. At <date HH:MM timezone> always stop and post `date`, the morning report, gaps, and any breaches as failures (breaches never extend the run).
```

- **Evaluator:** `/goal` cannot call tools and inspects only chat output, so the closing message must state results, `date`, gaps, and breaches directly. Background commands defer evaluation.
- **Limits:** 4,000-char cap; impossible conditions, expired auth, or exhausted credit clear the goal. Interactive sessions check in ~30m/1h/2h while idle; subscriptions auto-resume up to 3× after reset. Confirm live state via bare `/goal`.
- **Permissions:** Auto mode prompts after 3 consecutive denials and **allows pushing to any branch, including `main`**—protect remote branches. `Bash(git push *)` misses `git -C . push`.
- **Context & headless:** 1M models auto-compact at 400K (~367K trigger; `/autocompact`); default `high` effort. Headless: `claude -p "/goal ..." --permission-mode auto --permission-prompts none --output-format stream-json --verbose` (background timeout 10m default / 2h max unless `BASH_DEFAULT_TIMEOUT_MS`/`BASH_MAX_TIMEOUT_MS` raised).

## Codex

Docs: [long-running work](https://learn.chatgpt.com/docs/long-running-work), [persistent reasoning](https://developers.openai.com/api/docs/guides/persistent-reasoning), [AGENTS.md](https://learn.chatgpt.com/docs/agent-configuration/agents-md).

Send the checked `/goal` line or Persistent mode pointing to `TASK.md`, and verify the active indicator.

- **Catalog & limits:** Defaults to `OmitSkillDescriptions` (names/paths only). Combined `AGENTS.md` caps at 32 KiB (`project_doc_max_bytes`). `PreCompact`/`PostCompact` ignore stdout—reconcile from `TASK.md`, `MORNING_REPORT.md` **Handoff**, code, and artifacts.
- **Behavior:** Clients enforce ~24h wall-clock and ~4,000-char caps. Codex pauses on ambiguity and keeps optimizing unless stop criteria are explicit—state reversible choices and early-finish rules in `TASK.md`.
- **Permissions & headless:** Set sandbox/approvals first (network-isolated sandboxes block peer CLIs/remote jobs). `codex exec` is read-only by default; `--approve-for-me` allows workspace writes and cannot combine with `-s`.

## Antigravity

Docs: [goal](https://antigravity.google/docs/commands/goal/), [compact](https://antigravity.google/docs/commands/compact/), [rules](https://antigravity.google/docs/rules/).

Send the checked `/goal` line pointing to `TASK.md` and confirm Active Goal status.

- **Stop hook & milestones:** `/goal` has no turn limit; each stop repeats the launch text (keep it short) and checks deliverables against real output. At milestones, update `MORNING_REPORT.md` **Handoff** and run `/compact <focus>`.
- **Rules & permissions:** Rules truncate at 24 KB each (20K tokens shared across always-on rules)—keep run state run-local. Pre-approve commands or use `auto` with sandbox.
- **Headless:** `cd` into the worktree before `agy -p` (`--add-dir` does not change cwd); list models via `agy models`.

## OpenCode

Docs: [cli commands](https://opencode.ai/docs/cli/commands/), [permissions](https://opencode.ai/docs/permissions/), [policies](https://opencode.ai/docs/policies/).

Invoke via `@mainline-run` (or natural language); global rules live in `~/.config/opencode/AGENTS.md` (live reload).

- **No `/goal` stop hook:** Use `opencode run --model <provider/model#variant> --auto "..."` with an outer deadline (`timeout`) and explicit `TASK.md` cutoff; add `--standalone` for a private server/CI, `--archived` to hide scripted runs from inbox, and `--session <id>`/`--continue` to resume.
- **Permissions & policies:** V2 allows `external_directory` by default; add hard-deny `policies` (`tool.use`, e.g. `shell:git push *`) in `opencode.jsonc` before leaving (`--auto` still obeys `policies` and explicit denies).

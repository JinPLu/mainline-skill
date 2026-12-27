# Launching on Claude Code, Codex, and Antigravity

Details checked against official docs (2026-12-26) and local CLIs (Claude Code 2.1.354, Codex 0.179.0, agy 1.6.1). Check installed versions before relying on a limit.

## Before Leaving

- **Permissions & power.** Goal modes do not widen permissions—pre-approve routine cluster/CLI commands before leaving. On a laptop, plug in power and prevent sleep (`caffeinate -i` on macOS).
- **Effective deadline & mode.** Respect whichever deadline hits earliest among host print/session timeout, outer execution window, and user cutoff. Distinguish truly activated continuous Goal/Persistent mode from single-turn calls (e.g., `agy -p` / `claude -p` with slash commands disabled); without launcher-side report initialization and atomic updates, interruption delivery is best-effort.
- **Wake remote jobs.** Remote jobs wake nobody on their own; keep a bounded local background watcher that exits on completion, failure, or timeout, and log job IDs in `MORNING_REPORT.md` **Handoff**.
- **Quota & preflight.** Check remaining usage/overage. From the run dir (`SKILL_DIR` = path to `mainline-run`), run:

```sh
python3 "$SKILL_DIR/scripts/check_goal.py" --task TASK.md --goal-file goal.txt
```

[check_goal.py](../scripts/check_goal.py) also accepts `--goal-text`, `--claude-goal`, and `--json`. It checks `TASK.md` readability, rejects unresolved `<placeholder>` tokens outside fences, warns above 800 chars, and fails at ≥4,000 chars (host truncation/drop risk). Even `OK` reports `activation=unverified`: verify path/deadline by eye, send in the right worktree, and confirm live host activation.

## Claude Code

Docs: [goal](https://code.claude.com/docs/en/goal), [permission modes](https://code.claude.com/docs/en/permission-modes), [unattended runs](https://code.claude.com/docs/en/best-practices#let-claude-run-without-you).

Validate a single standalone line with `--claude-goal`:

```text
/goal Follow <run-dir>/TASK.md keeping <critical boundary>. End when chat shows the morning report, <acceptance output>, and review status. At <date HH:MM timezone> always stop and post `date`, the morning report, gaps, and any breaches as failures (breaches never extend the run).
```

- **Final-reply evaluator:** `/goal` cannot call tools and inspects only chat output, so the closing message must state results, `date`, gaps, and breaches directly—writing files alone is not enough. Background commands defer evaluation.
- **Limits & check-ins:** 4,000-char cap; impossible conditions, expired auth, or exhausted credit clear the goal. Interactive sessions check in around 30m/1h/2h while idle; subscriptions auto-resume up to three times after reset. Confirm live state via bare `/goal` before leaving or retrying.
- **Permissions & auto-mode push risk:** Auto mode prompts after three consecutive denials (first times out, second blocks) and **allows pushing to any branch, including `main`**—protect remote branches. `Bash(git push *)` misses `git -C . push`.
- **Context, effort & headless:** 1M models default to 400K auto-compaction (~367K trigger; see `/autocompact`). Default to `high` effort. Headless: `claude -p "/goal ..." --permission-mode auto --permission-prompts none --output-format stream-json --verbose` (background timeout: 10m default / 2h max unless `BASH_DEFAULT_TIMEOUT_MS` and `BASH_MAX_TIMEOUT_MS` are raised).

## Codex

Docs: [long-running work](https://learn.chatgpt.com/docs/long-running-work), [persistent reasoning](https://developers.openai.com/api/docs/guides/persistent-reasoning), [AGENTS.md](https://learn.chatgpt.com/docs/agent-configuration/agents-md).

Send the checked `/goal` line or select Persistent mode pointing to `TASK.md`, and verify the active indicator.

- **Catalog & limits:** Codex defaults to `OmitSkillDescriptions` (catalog shows skill names/paths only). Combined `AGENTS.md` discovery caps at 32 KiB (`project_doc_max_bytes`). `PreCompact`/`PostCompact` ignore plain stdout—reconcile from `TASK.md`, `MORNING_REPORT.md` **Handoff**, code, and disk artifacts.
- **Behavior:** Clients enforce ~24h wall-clock and ~4,000-char goal caps. Codex pauses on ambiguity and keeps optimizing unless stop criteria are clear—explicitly state overnight reversible choices and early-finish criteria in `TASK.md`.
- **Permissions & headless:** Set sandbox/approvals first (network-isolated sandboxes block peer CLIs and remote jobs). `codex exec` is read-only by default; `--approve-for-me` allows workspace writes and cannot combine with `-s`.

## Antigravity

Docs: [goal](https://antigravity.google/docs/commands/goal/), [compact](https://antigravity.google/docs/commands/compact/), [rules](https://antigravity.google/docs/rules/).

Send the checked `/goal` line pointing to `TASK.md` and confirm the Active Goal indicator (app) or CLI status.

- **Stop hook & milestones:** `/goal` has no turn limit; each stop attempt repeats the launch text (keep it short) and checks deliverables against real output. At milestones, update `MORNING_REPORT.md` **Handoff** and run `/compact <focus>` (focus becomes the next request).
- **Rules & permissions:** Rules truncate at 24 KB each, with 20K tokens shared across always-on rules—keep run state run-local. Pre-approve commands or use `auto` with the sandbox.
- **Headless:** `cd` into the worktree before `agy -p` (`--add-dir` does not change cwd); list models via `agy models`.

---
name: mainline-run
description: Use when drafting, running, resuming, or debriefing a multi-hour or unattended open-space agent run (过夜跑、长跑、无人值守、/goal、Persistent、TASK.md、晨报), with or without docs/project/MAINLINE.md. Skip immediate single-turn work, status checks, and reminders.
---

# Mainline Run

Run multi-hour/unattended open-space work with or without `docs/project/MAINLINE.md` (if present, read-only—never mutate it; otherwise align from chat).

## 1. Pre-Run Alignment (Read-Only)
Stay read-only; inspect `MAINLINE.md` (if present), live jobs, and capacity. Reply concisely (~300–600 Chinese chars soft reference):
- **Guaranteed morning value** whether the main bet wins or fails.
- **Unshrunk full-denominator standard, boundaries, and capacity**: separate total GPU-hours from concurrent GPUs; idle cards/prior grants are not approval—user picks open use or a cap.
- **Starting point only** (no preset multi-step route list) plus ≤3 open decisions with recommendations; wait for confirmation.

## 2. Writing `TASK.md` (Immutable Contract)
Write `local/runs/<id>/TASK.md` (off `main` commits). Write a concise, run-specific contract. Preserve every decision, acceptance-critical exception, rejection and permission boundary. Point to stable source files for existing definitions and evidence. Do not restate data dictionaries, experiment histories or this Skill. Avoid telegraphese, pre-scripted routes, fixed script/column names, or canned frameworks. **`TASK.md` stays unchanged during execution**; progress and handoff live in `MORNING_REPORT.md`.

Cover four run-specific parts:
1. **Goal, context, and prior rejections**: real problem, criteria (from `MAINLINE.md` if present), and ruled-out routes.
2. **Unshrunk full-denominator acceptance standard**: exact metric edge cases (never simplify into broken shorthand) and shortcuts that do not count.
3. **Allowed scope, hard boundaries, and unconditional cutoff**: writable paths, OS-level holdout isolation where possible, compute/API limits, and an unconditional stop at cutoff decoupled from pass/fail (Claude `/goal` inspects final chat output—state results, timestamp, gaps, and breaches directly).
4. **Run-specific delivery and exploration terms**: expected outputs, run-specific constraints, and peer-review authorization.

## 3. Hand Over
Deliver `TASK.md`, exact launch command ([hosts.md](references/hosts.md)), and external guardrails (branch protection, read-only holdouts, deny rules, spend caps). Preflight with [check_goal.py](scripts/check_goal.py) (`--claude-goal` for Claude Code) and verify live activation before claiming active; inspect original session and live jobs before retrying.

## 4. Execution
Start execution by creating or resuming `MORNING_REPORT.md` before exploratory work. Keep it usable if interrupted now. When a computation produces evidence, have it publish the corresponding provisional result to the report alongside its raw output. Record what remains uncertain before pursuing another question.
- Own methods, experiment order, questioning premises, and neighbor-paper checks (`clear-eyed-reading`); reversible choices in scope belong to you.
- Verify the evaluator catches bad cases and test the strongest simple/zero-training baseline early; audit negatives and positives symmetrically from raw files.
- Drop dead ends on sound counter-evidence. If evidence overturns the premise, solidify falsification and bring 1–2 equal-value replacements alongside the original. For open-direction scouting (4–8h default), return ranked candidates without editing `MAINLINE.md`.
- Run isolated read-only review ([peer-cli.md](references/peer-cli.md)) only when available, authorized, and asynchronous within the remaining window; otherwise skip immediately, self-verify raw files, and disclose the omission—never block delivery.

## 5. Morning Report (`MORNING_REPORT.md`)
Write in concise colleague style (~400–900 Chinese chars visible body soft reference), updating atomically without wiping prior progress on resume. Mark in-progress drafts `[进行中]` (unknowns and gaps are expected); give the full verdict in the final report:
- Lead with current/final verdict and full-denominator numbers vs the simple baseline.
- Optional pure-ASCII diagram only if a failure funnel or branches replace prose (no status boxes/line cap).
- State claims moved, fell, or unverified, spend vs window, clearest next decision, and a compact raw-path footer (no inline `file://...#L` clutter).
- Keep the bottom **Handoff** block reconciled against code, live jobs, and disk artifacts while running; close or remove on completion.

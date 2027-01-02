# Mainline Skill Repository Guidelines

Every component in this repository must pass four checks in order:
1. **Necessary** — drop multi-version shims, redundant wrappers and weak-model scaffolding that frontier models and hosts already solve.
2. **Concise** — keep one authoritative source per concern with minimal token and code surface.
3. **Native-first** — leave execution, planning modes, subagents/swarms, tools and permissions to the host.
4. **Human-centered** — optimize for direct judgment, low cognitive load, clear human authority over goals/spend, and zero-noise diagnostics.

## Architecture & Rule Ownership

Apply a strict placement test before adding or moving any rule:
- **`policy/global.md` (≤220 words)** owns *only* standing cross-project preferences, read-only review precedence, primary-text paper verification routing, living-memory invariants, and the brief 4-skill router that must stay active before any Skill loads and after context compaction.
- **`skills/mainline-discuss/SKILL.md` (≤450 words, single file)** owns *only* finding, settling, and holding a project's mainline in synchronous discussions and updating `docs/project/MAINLINE.md` (unshackled colleague style, no auto-spawned subagents). Frontmatter contains only `name: mainline-discuss` and `description` starting with `Use when `, with zero `references/` files and zero duplication of `policy/global.md`.
- **`skills/mainline-run/`** (absorbs `long-run`) owns open-space multi-hour and unattended execution, compatible with or without `docs/project/MAINLINE.md`:
  - `SKILL.md` (≤600 words; frontmatter `name: mainline-run` and `description` starting with `Use when `) — read-only pre-run alignment, immutable `TASK.md` contract, open exploration, incremental `MORNING_REPORT.md` with bottom **Handoff** block.
  - `scripts/check_goal.py` — offline launch/placeholder preflight (warns above 800 chars, fails at ≥4,000 chars, no recovery-header check in `TASK.md`).
  - `references/hosts.md` (≤700 words) — factual host quirks and launch commands for Claude Code, Codex, Antigravity, and OpenCode.
  - `references/peer-cli.md` (≤600 words) — isolated, non-blocking read-only peer CLI commands and billing/sandbox checks.
- Reviewing and paper reading belong to `clear-eyed-review` and `clear-eyed-reading` (`clear-eyed-skills`); only `mainline-discuss` maintains `docs/project/MAINLINE.md` (evidence may update claim assessments within tested conditions; changes to user-owned goals, commitments or spend need approval), while the other three skills read it read-only.
- **`README.md`** (English) and **`README_ZH.md`** (Simplified Chinese) speak to users: what both skills do, what `MAINLINE.md` looks like, installing, and what the installer touches. Keep both in step without version history or paraphrases of policy/skill text.
- **`CHANGELOG.md`** and **`CHANGELOG_ZH.md`** hold release history matching `VERSION`.
- **`CONTRIBUTING.md`** covers how to change the repository, and **`SECURITY.md`** what the installer may touch.
- **`scripts/mainline.py`** (invoked via `./install.sh`) owns the 5-host CLI (`antigravity`/`agy`, `codex`, `claude`, `cursor`, `opencode`, `all`, `refresh`, `uninstall`, `policy`) installing both `mainline-discuss` and `mainline-run` recursively, safely pruning pristine legacy `mainline` and `long-run` installs on install/refresh without touching user edits or `clear-eyed-*`, and read-only `doctor`.

## Safety & Verification

- Never modify files or user text outside this repository's managed `mainline-discuss` / `mainline-run` Skill entries, verified pristine legacy `mainline` / `long-run` directories, and `<!-- MAINLINE_GLOBAL_START --> ... <!-- MAINLINE_GLOBAL_END -->` managed block. Preflight all target hosts before writing so failed runs make no partial changes.
- Run `./scripts/validate.sh` to verify shell syntax, semver `VERSION`, two-skill layout/frontmatter/link/word-count invariants, privacy hygiene, changelogs matching `VERSION`, `check_goal.py` tests, and throwaway-`HOME` behavior tests.

## Releasing

Update `VERSION` and both changelogs in the same commit, validate, push `main`, then tag `vX.Y.Z` and publish a GitHub release with that version's changelog entry. Use a major version when users must do something to upgrade.

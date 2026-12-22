# Mainline Skill Repository Guidelines

Every component in this repository must pass four checks in order:
1. **Necessary** — drop multi-version shims, redundant wrappers and ceremony that hosts already solve.
2. **Concise** — keep one authoritative source per concern with minimal token and code surface.
3. **Native-first** — leave execution, planning modes, subagents/swarms, tools and permissions to the host.
4. **Human-centered** — optimize for direct judgment, low cognitive load, clear human authority over goals/spend, and zero-noise diagnostics.

## Architecture & Rule Ownership

Apply a strict placement test before adding or moving any rule:
- **`policy/teamwork-global.md`** owns *only* standing cross-project preferences and cross-host living-memory invariants that must stay active before any Skill loads and after context compaction. Keep it free of prose formulas, syntactic code ban lists and document templates.
- **`skills/mainline/SKILL.md`** owns *only* finding, settling and holding a project's mainline: widening while the direction is open, turning the user's choice into one falsifiable claim in `docs/project/MAINLINE.md`, and deciding what new evidence does to it. Reviewing belongs to `clear-eyed-*` and unattended briefs to `long-run`; all three read the same mainline file. Leave out critique checklists the models already apply unprompted. Frontmatter contains only `name` and `description` (`description` starts with `Use when `), with zero `references/` files and zero duplication of `policy/teamwork-global.md`.
- **`README.md`** stays concise and outcome-focused (purpose, 4-check philosophy, 2-file boundary, CLI usage and 4-host table) without multi-version history or paraphrasing policy/skill prose.
- **`scripts/teamwork.py`** (invoked via `./install.sh`) owns the 4-host CLI (`antigravity`/`agy`, `codex`, `claude`, `cursor`, `all`, `refresh`, `uninstall`, `policy`) and read-only `doctor` (global hosts + current directory when `docs/project/` exists, or opt-in `--project PATH`), with zero multi-version marker shims. Teamwork installs no agents, hooks or project-local boilerplate blocks.

## Safety & Verification

- Never modify files or user text outside Teamwork's own `mainline` Skill entry and `<!-- TEAMWORK_GLOBAL_START --> ... <!-- TEAMWORK_GLOBAL_END -->` managed block. Preflight all target hosts before writing so failed runs make no partial changes.
- Run `./scripts/validate.sh` to verify shell syntax, semver `VERSION`, `SKILL.md` single-file/frontmatter invariants, and throwaway-`HOME` behavior tests.

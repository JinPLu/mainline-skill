# Mainline Skill Repository Guidelines

Every component in this repository must pass four checks in order:
1. **Necessary** — drop multi-version shims, redundant wrappers and ceremony that hosts already solve.
2. **Concise** — keep one authoritative source per concern with minimal token and code surface.
3. **Native-first** — leave execution, planning modes, subagents/swarms, tools and permissions to the host.
4. **Human-centered** — optimize for direct judgment, low cognitive load, clear human authority over goals/spend, and zero-noise diagnostics.

## Architecture & Rule Ownership

Apply a strict placement test before adding or moving any rule:
- **`policy/global.md`** owns *only* standing cross-project preferences and cross-host living-memory invariants that must stay active before any Skill loads and after context compaction. Keep it free of prose formulas, syntactic code ban lists and document templates.
- **`skills/mainline/SKILL.md`** owns *only* finding, settling and holding a project's mainline: widening while the direction is open, recording the user's criteria and rejections from the first conversation, keeping the user-owned problem, insight and contributions apart from the claims they rest on in `docs/project/MAINLINE.md`, answering from those claims, and deciding what new evidence does to each. Reviewing belongs to `clear-eyed-*` and unattended briefs to `long-run`; all three read the same mainline file. Leave out critique checklists the models already apply unprompted. Frontmatter contains only `name` and `description` (`description` starts with `Use when `), with zero `references/` files and zero duplication of `policy/global.md`.
- **`README.md`** (English) and **`README_ZH.md`** (Simplified Chinese) speak to users: what the skill does for them, what the file looks like, installing, and what the installer touches. Keep the two in step, and leave out version history and paraphrases of the policy or skill text.
- **`CHANGELOG.md`** and **`CHANGELOG_ZH.md`** hold the history, one entry per released version, in terms of what users notice. State what was tested and what was not. The newest entry matches `VERSION`.
- **`CONTRIBUTING.md`** covers how to change the repository, and **`SECURITY.md`** what the installer may touch.
- **`scripts/mainline.py`** (invoked via `./install.sh`) owns the 4-host CLI (`antigravity`/`agy`, `codex`, `claude`, `cursor`, `all`, `refresh`, `uninstall`, `policy`) and read-only `doctor` (global hosts + current directory when `docs/project/` exists, or opt-in `--project PATH`), with zero multi-version marker shims. The installer adds no agents, hooks or project-local boilerplate blocks.

## Safety & Verification

- Never modify files or user text outside this repository's own `mainline` Skill entry and `<!-- MAINLINE_GLOBAL_START --> ... <!-- MAINLINE_GLOBAL_END -->` managed block. Preflight all target hosts before writing so failed runs make no partial changes.
- Run `./scripts/validate.sh` to verify shell syntax, semver `VERSION`, `SKILL.md` single-file/frontmatter invariants, changelogs that match `VERSION`, relative links in the root documents, and throwaway-`HOME` behavior tests.

## Releasing

Update `VERSION` and both changelogs in the same commit, validate, push `main`, then tag `vX.Y.Z` and publish a GitHub release with that version's changelog entry. Use a major version when users must do something to upgrade.

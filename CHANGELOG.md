# Changelog

**English** | [简体中文](CHANGELOG_ZH.md)

User-facing release notes for **Mainline (`mainline`)**, an agent skill that settles a project's direction with you and keeps every session building on it.

## [v5.0.0] — 2026-12-22

A new name and a single job. Earlier versions covered collaboration in general, loaded often, and rarely changed what agents did. This one only finds, settles, and holds a project's main direction. It was redesigned after reading real project sessions and Anthropic's published guidance on skills and research agents.

- **Breaking: renamed.** The skill is now `mainline`, the repository is `mainline-skill`, project notes live in `docs/project/`, and the markers in global instruction files have changed. Run `./install.sh uninstall all` with your old version before you update. In Cursor, delete the old block by hand.
- **New: one file for the direction.** `docs/project/MAINLINE.md` holds the insight, the contributions, the condition for dropping them, the current test, and what you ruled out. It is written from the first conversation, while the direction is still open.
- **New: two levels.** You own the insight and the contributions. The agent runs the current test and may replace it. A failed test no longer reads as a failed project.
- **New: rejections stay rejected.** Your objections are recorded in your own words, and later ideas are checked against them.
- **New: less churn.** Without new evidence or a new word from you, the candidates and the recommendation stay the same from one session to the next.
- **New: a reminder in the working agreements** asks agents to load the skill for direction questions even when you name another skill. In real sessions it was sometimes skipped; whether this line fixes that is not yet known.
- **Docs:** English and Chinese READMEs, this changelog, and contributing and security notes.

**How far this was tested.** On one made-up project, with two runs per version on Claude Opus 5.6, the previous draft left no record of a rejected idea in either run and offered it again in one. This version recorded it both times and kept the same candidates in the next session. Both versions correctly kept the direction after a failed overnight run. Known gaps: the file tends to run longer than its one-screen target, and Codex, Antigravity, Cursor, and long projects have not been measured.

## Earlier Versions

Versions 1.1.0 to 4.0.0 belong to the earlier, broader design. Their notes are on the [releases page](https://github.com/JinPLu/mainline-skill/releases) and in the git tags.

[v5.0.0]: https://github.com/JinPLu/mainline-skill/releases/tag/v5.0.0

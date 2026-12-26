# Contributing

Contributions, sanitized failure reports, and short improvements are welcome.

## Design Principles

Every part of this repository passes four checks, in this order: it is necessary, it is concise, it leaves to the host what the host already does, and it keeps goals and spending in human hands.

1. **Add a rule only for a failure someone saw,** and say which one in the pull request. Subtract before adding.
2. **Put it in the right place.** The method for finding and holding a direction belongs in `skills/mainline/SKILL.md`. A preference that must hold before any skill loads belongs in `policy/global.md`. Reviewing belongs to [Clear-Eyed Skills](https://github.com/JinPLu/clear-eyed-skills) and unattended runs to [Long Run Skill](https://github.com/JinPLu/long-run-skill).
3. **Give the reason with the rule.** An agent that knows why can tell what a rule covers.
4. **Keep the skill a single file** in plain, platform-neutral English. It answers in the user's language.
5. **Protect privacy.** Never commit unpublished work, private transcripts, credentials, or personal paths.

## Before You Commit

```sh
./scripts/validate.sh
git diff --check
```

Use the [decision and routing cases](evals/decisions.md) to compare no skill, a released tag and the candidate under the same conditions. Score the decision separately from the document structure.

When the skill's wording changes, compare the old and new versions on a small made-up project, in fresh sessions: propose a direction, have the user reject it, then continue in a new session. Read what was written to `MAINLINE.md` and whether the rejected idea comes back. A single run varies a lot, so repeat it.

When behavior or commands change, update both READMEs, both changelogs, and `VERSION` together.

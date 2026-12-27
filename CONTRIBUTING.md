# Contributing

Contributions, sanitized failure reports, and short improvements are welcome.

## Design Principles

Every part of this repository passes four checks, in this order: it is necessary, it is concise, it leaves to the host what the host already does, and it keeps goals and spending in human hands.

1. **Add a rule only for a failure someone saw,** and say which one in the pull request. Subtract before adding.
2. **Put it in the right place.** Standing invariants and the 4-skill router belong in `policy/global.md` (≤220 words). Synchronous direction and `MAINLINE.md` stewardship belong in `skills/mainline-discuss/SKILL.md` (≤450 words, single file). Multi-hour and unattended open-space runs belong in `skills/mainline-run/` (`SKILL.md`, `scripts/check_goal.py`, `references/hosts.md`, `references/peer-cli.md`). Reading papers and read-only reviews belong to [Clear-Eyed Skills](https://github.com/JinPLu/clear-eyed-skills).
3. **Give the reason with the rule.** An agent that knows why can tell what a rule covers.
4. **Write plain, platform-neutral English** in skill instructions; they follow the user's language at runtime.
5. **Protect privacy.** Never commit unpublished work, private transcripts, credentials, or personal paths.

## Before You Commit

```sh
./scripts/validate.sh
git diff --check
```

Use the [decision and routing cases](evals/decisions.md) to compare no skill, a released tag and the candidate under the same conditions. Score the decision separately from the document structure.

When behavior or commands change, update both READMEs, both changelogs, and `VERSION` together.

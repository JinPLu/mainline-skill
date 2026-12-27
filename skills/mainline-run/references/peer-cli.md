# Isolated Read-Only Peer Review

Use an independent read-only reviewer only when valuable (e.g., before major compute or contested findings), authorized, and bounded by the remaining window. Prefer another vendor model (check `agy`'s model, which can serve Claude); fall back to a fresh read-only subagent if no peer CLI is available.

## Non-Blocking Fail-Open Rule

Never block delivery. Run peer checks **asynchronously via the host** (background task/subagent) with wait time bounded by the remaining execution window—never wait past the earliest deadline or delay `MORNING_REPORT.md`. If async execution, read-only isolation, or a peer CLI/subagent is unavailable, the host is headless/network-isolated, or the check times out/fails, **skip immediately**, verify decisive raw files yourself, and disclose the omission in `MORNING_REPORT.md`.

## Evidence Isolation

Write `reviews/<round>/question.md` outside the evidence tree containing only:
- Verbatim goal, unshrunk full-denominator acceptance standard, and hard boundaries from `TASK.md`.
- Neutral questions on the claims under review.
- Absolute paths to worktree, code, samples, and raw logs.

**Withhold** executor narrative, conclusions, progress notes, and prior reviews. (For user-requested independent cross-design, use the same isolation: goal, criteria, and primary paths only.)

Ask the reviewer to read primary files without editing or delegating, check whether the unshrunk target holds, hunt for confounders, denominator drops, evaluator flaws, or simpler rivals, report only decision-changing findings with `file:line` or sample IDs, and note unreadable files. Verify against source files that decisive files were actually opened—exit code or a path list proves nothing. Link the question, reply, model, and timestamp in the morning report footer.

## Billing and Sandbox Safety

- **Billing:** Verify active account, exact model, quota, and overage rules before launch; unsetting API keys alone does not stop charges. [Claude print mode](https://code.claude.com/docs/en/model-config#fable-and-usage-credits) may bill usage credits without confirmation; default to `CLAUDE_REVIEW_EFFORT=high` and reserve `xhigh` for major calls.
- **Isolation:** Keep evidence read-only on disk where possible and inspect effective tools first. Skipping user config still leaves project/system layers—run from a clean root with no writable MCPs or extensions; skip the peer if any write path remains.

## Tested Read-Only CLI Commands

Checked 2026-12-27 (Claude Code 2.1.358, Codex 0.180.0, agy 1.6.4). Launch only the chosen block **asynchronously via the host** (never foreground-blocking) with `PEER_TIMEOUT_SEC` strictly below the remaining window; use `gtimeout` if `timeout` is absent.

```bash
# Launch asynchronously via host background execution; never block delivery.
# Set absolute paths and PEER_TIMEOUT_SEC < remaining window (e.g., 300).
cd "${WORKTREE:?set review root}" || exit 1
: "${REVIEW:?set fresh review dir}" "${RAW_LOGS:?set log dir}" "${PEER_TIMEOUT_SEC:?set < remaining window}"

# Claude Code: read-only file tools only, settings ignored
env -u ANTHROPIC_API_KEY -u ANTHROPIC_AUTH_TOKEN -u ANTHROPIC_BASE_URL \
timeout "$PEER_TIMEOUT_SEC" claude -p --model "${CLAUDE_MODEL:?verify billing first}" \
  --effort "${CLAUDE_REVIEW_EFFORT:-high}" --restricted \
  --permission-mode dontAsk --permission-prompts none \
  --tools Read,Glob,Grep --allowedTools Read,Glob,Grep \
  --disable-slash-commands --no-session-persistence --strict-mcp-config \
  --add-dir "$WORKTREE" --add-dir "$RAW_LOGS" \
  < "$REVIEW/question.md" > "$REVIEW/claude.md"

# Codex: read-only sandbox with reduced tool surface
env -u OPENAI_API_KEY \
timeout "$PEER_TIMEOUT_SEC" codex -a never exec -s read-only -m "${OPENAI_MODEL:?verify billing first}" -C "$WORKTREE" \
  --ignore-user-config --no-read-memories --web-search disabled \
  --disable apps --disable plugins --disable hooks --disable multi_agent_v2 \
  --disable browser_use --disable computer_use --disable skill_mcp_dependency_install \
  --skip-git-repo-check --ephemeral --no-subagents \
  -o "$REVIEW/codex.md" - < "$REVIEW/question.md"

# Antigravity: pick a gemini-* model from `agy models`.
# Keep "command(*)" denied so headless mode never exits empty on an unpromptable shell call.
env -u GOOGLE_API_KEY -u GEMINI_API_KEY \
timeout "$PEER_TIMEOUT_SEC" agy -p "$(cat "$REVIEW/question.md")" --model "${GEMINI_MODEL:?verify billing first}" \
  --sandbox --disable-slash-commands --print-timeout "${PEER_TIMEOUT_SEC}s" \
  --add-dir "$WORKTREE" --add-dir "$RAW_LOGS" \
  --settings '{"permissions":{"allow":["read_file(*)"],"deny":["write_file(*)","command(*)","unsandboxed(*)","mcp(*)","read_url(*)","execute_url(*)"]}}' \
  > "$REVIEW/agy.md"
```

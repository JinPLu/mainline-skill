#!/usr/bin/env python3
"""Check a run's TASK.md and exact launch text without contacting a host."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import re


FENCE = re.compile(r"^ {0,3}(`{3,}|~{3,})")
# Require a name or ellipsis. Leave numeric comparisons and Markdown URLs alone.
PLACEHOLDER = re.compile(r"<(?![a-zA-Z][\w+.-]*://)(?:[^\W\d]|\.{3}|…)[^<>\r\n]*>")


def inspect_text(text: str) -> list[str]:
    """Return unresolved angle-bracket placeholders outside fenced code blocks."""
    fence = ""
    missing: list[str] = []
    for number, line in enumerate(text.splitlines(), 1):
        stripped = line.strip()
        if fence:
            if stripped.startswith(fence) and not stripped.strip(fence[0]):
                fence = ""
        elif match := FENCE.match(line):
            fence = match[1]
        elif PLACEHOLDER.search(line):
            missing.append(f"line {number}: replace angle-bracket placeholder")
    return missing


def read_text(path: Path, errors: list[str]) -> str:
    try:
        # Keep the exact launch length, including CRLF and trailing newlines.
        return path.read_bytes().decode("utf-8")
    except (OSError, UnicodeError) as exc:
        errors.append(f"{path}: cannot read UTF-8 text ({exc})")
        return ""


def positive(value: str) -> int:
    number = int(value)
    if number < 1:
        raise argparse.ArgumentTypeError("expected a positive character count")
    return number


def main() -> int:
    parser = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--task", required=True, type=Path)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--goal-text")
    source.add_argument("--goal-file", type=Path)
    parser.add_argument(
        "--max-goal-chars",
        type=positive,
        default=800,
        help="soft launch budget warning threshold including prefix and newlines",
    )
    parser.add_argument(
        "--host-limit",
        type=positive,
        default=4000,
        help="exclusive hard host limit, at most 4000",
    )
    parser.add_argument(
        "--claude-goal",
        action="store_true",
        help="check a standalone Claude Code /goal line without sending it",
    )
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()

    errors: list[str] = []
    warnings: list[str] = []
    task = read_text(args.task, errors)
    goal = (
        read_text(args.goal_file, errors)
        if args.goal_file is not None
        else args.goal_text
    )
    task_issues = inspect_text(task)
    goal_issues = inspect_text(goal)
    if not task.strip():
        errors.append("TASK.md must be readable and nonempty")
    errors.extend(f"TASK.md {issue}" for issue in task_issues)
    errors.extend(f"goal {issue}" for issue in goal_issues)

    if args.claude_goal:
        # A final file newline is fine. Count it toward the original size budget.
        lines = goal.splitlines()
        condition = goal.removeprefix("/goal ").strip()
        if (
            len(lines) != 1
            or not goal.startswith("/goal ")
            or not condition
            or condition.casefold()
            in {"clear", "stop", "off", "reset", "none", "cancel"}
        ):
            errors.append(
                "send /goal and its condition on one line, separate from the brief"
            )

    limit = min(4000, args.host_limit)
    budget = min(limit - 1, args.max_goal_chars) if limit > 1 else 0
    if not goal.strip():
        errors.append("launch text is empty")
    elif len(goal) >= limit:
        errors.append(
            f"goal must be < {limit} characters or the host may truncate or drop it"
        )
    elif len(goal) > budget:
        warnings.append(
            f"goal exceeds recommended {budget} characters; consider shortening it"
        )

    result = "FAIL" if errors else "OK"
    stats = dict(
        task_chars=len(task),
        goal_chars=len(goal),
        activation="unverified",
    )
    if args.json:
        print(
            json.dumps(
                dict(result=result, **stats, errors=errors, warnings=warnings)
            )
        )
    else:
        print(result, *(f"{key}={value}" for key, value in stats.items()))
        for message in warnings:
            print("WARNING:", message)
        for message in errors:
            print("ERROR:", message)
    return int(bool(errors))


if __name__ == "__main__":
    raise SystemExit(main())

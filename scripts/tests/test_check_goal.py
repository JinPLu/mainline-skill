"""Unit tests for skills/mainline-run/scripts/check_goal.py."""

from __future__ import annotations

import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

CHECK = Path(__file__).resolve().parents[2] / "skills/mainline-run/scripts/check_goal.py"


class GoalPreflightTests(unittest.TestCase):
    def setUp(self) -> None:
        folder = tempfile.TemporaryDirectory(prefix="mainline-check-goal-")
        self.addCleanup(folder.cleanup)
        self.task = Path(folder.name) / "TASK.md"
        self.task.write_text("# Immutable run contract\n\nComplete the full-denominator check.\n", encoding="utf-8")

    def check(self, expected: int, *args: str) -> dict:
        run = subprocess.run(
            [sys.executable, str(CHECK), "--task", str(self.task), "--json", *args],
            capture_output=True,
            text=True,
        )
        self.assertEqual(run.returncode, expected, run.stdout + run.stderr)
        report = json.loads(run.stdout)
        self.assertEqual(report["result"], "FAIL" if expected else "OK")
        self.assertEqual(bool(report["errors"]), bool(expected))
        return report

    def test_text_check_never_confirms_activation(self) -> None:
        for text in ("Read TASK.md", "/goal Read TASK.md"):
            report = self.check(0, "--goal-text", text)
            self.assertEqual(report["activation"], "unverified")
            self.assertNotIn("recovery_chars", report)
        run = subprocess.run(
            [sys.executable, str(CHECK), "--task", str(self.task), "--goal-text", "Read TASK.md"],
            capture_output=True,
            text=True,
        )
        self.assertEqual(run.returncode, 0)
        self.assertIn("activation=unverified", run.stdout)

    def test_immutable_task_has_no_header_or_total_length_cap(self) -> None:
        long_prose = "# Goal\n\n" + ("Natural prose without dividers. " * 200)
        self.task.write_text(long_prose, encoding="utf-8")
        report = self.check(0, "--goal-text", "/goal Follow TASK.md until 07:00 UTC.")
        self.assertEqual(report["task_chars"], len(long_prose))
        self.assertEqual(report["warnings"], [])

    def test_claude_launch_line(self) -> None:
        invalid = (
            "/goal",
            "/goal    ",
            " /goal run",
            "Go:\n/goal run",
            "> /goal run",
            "Read TASK.md",
            "/goal run\nBrief",
            "/goal run\r/goal other",
            "/goal run\u2028more",
            "/goal run\n\n",
            "/goal clear",
            "/goal  STOP ",
            "/goal cancel",
            "/goal off",
            "/goal reset",
            "/goal none",
        )
        for text in invalid:
            with self.subTest(text=text):
                self.check(1, "--claude-goal", "--goal-text", text)
        for ending in ("", "\n", "\r\n"):
            command = "/goal Check TASK.md. Stop at 06:00 UTC." + ending
            report = self.check(0, "--claude-goal", "--goal-text", command)
            self.assertEqual(report["goal_chars"], len(command))
            self.assertEqual(report["activation"], "unverified")
        self.check(0, "--claude-goal", "--goal-text", "/goal Clear stale artifacts after approval")
        self.check(0, "--goal-text", "Continue in Persistent mode.\nSee TASK.md.")

    def test_length_boundaries_warn_over_800_and_fail_at_4000(self) -> None:
        cases = [
            (800, 0, False),
            (801, 0, True),
            (3999, 0, True),
            (4000, 1, False),
            (4001, 1, False),
        ]
        for size, status, expect_warn in cases:
            with self.subTest(size=size):
                goal = "/goal " + "验" * (size - 6)
                report = self.check(status, "--goal-text", goal)
                self.assertEqual(report["goal_chars"], size)
                self.assertEqual(bool(report["warnings"]), expect_warn)
        # Host limit is capped at 4000 even if a larger value is passed.
        self.check(1, "--goal-text", "a" * 4000, "--host-limit", "5000")
        # Custom warning threshold works cleanly.
        report = self.check(0, "--goal-text", "a" * 50, "--max-goal-chars", "40")
        self.assertTrue(report["warnings"])

    def test_placeholders_and_fences(self) -> None:
        text = "Keep <12 and <=800, see <https://example.com>.\n```md\n<TASK.md>\n```\n"
        self.task.write_text(text, encoding="utf-8")
        self.check(0, "--goal-text", "x<12 and y>4\n~~~\n<demo>\n~~~")
        for token in ("<placeholder>", "<progress-file>", "<the question...>", "<HH:MM...>"):
            with self.subTest(token=token):
                self.check(1, "--goal-text", "/goal " + token)
        self.task.write_text(text + "<TASK.md>", encoding="utf-8")
        self.check(1, "--goal-text", "go")

    def test_files_and_unreadable_inputs(self) -> None:
        goal = self.task.with_name("goal.txt")
        self.check(1, "--goal-file", str(goal))
        goal.write_bytes(b"go\r\n")
        report = self.check(0, "--goal-file", str(goal))
        self.assertEqual(report["goal_chars"], 4)
        self.check(1, "--goal-file", str(goal), "--host-limit", "4")
        self.check(1, "--goal-text", " ")
        for data in (b"", b"   \n", b"\xff"):
            self.task.write_bytes(data)
            self.check(1, "--goal-text", "go")
        self.task.unlink()
        self.check(1, "--goal-text", "go")


if __name__ == "__main__":
    unittest.main()

"""Behavior tests for installation, policy isolation, refresh, uninstall, and doctor."""

from __future__ import annotations

import os
import subprocess
import sys
import unittest
from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
from pathlib import Path
from unittest.mock import patch

sys.path[:0] = [str(path) for path in Path(__file__).resolve().parents[:2]]

import mainline  # noqa: E402
from harness import POLICY_END, POLICY_START, ROOT, InstallerCase, snapshot, split_managed  # noqa: E402


class InstallAndParityTests(InstallerCase):
    SKILL_PATHS = {
        "antigravity": ".gemini/config/skills/mainline",
        "codex": ".agents/skills/mainline",
        "claude": ".claude/skills/mainline",
        "cursor": ".cursor/skills/mainline",
    }
    POLICY_PATHS = {
        "antigravity": ".gemini/GEMINI.md",
        "codex": ".codex/AGENTS.md",
        "claude": ".claude/CLAUDE.md",
    }

    def test_all_four_hosts_receive_identical_skill_and_canonical_policy(self) -> None:
        self.cli_ok("all")

        expected_skill = (ROOT / "skills" / "mainline" / "SKILL.md").read_bytes()
        expected_policy = self.cli_ok("policy").stdout

        for host, rel_skill in self.SKILL_PATHS.items():
            skill_dir = self.home / rel_skill
            self.assertEqual((skill_dir / "SKILL.md").read_bytes(), expected_skill, host)
            self.assertTrue((skill_dir / ".mainline-version").is_file(), host)

        for host, rel_policy in self.POLICY_PATHS.items():
            text = (self.home / rel_policy).read_text(encoding="utf-8")
            self.assertEqual(text, expected_policy, host)

    def test_agy_alias_and_multi_host_selection_only_touch_requested_hosts(self) -> None:
        self.cli_ok("agy", "codex")

        self.assertTrue((self.home / self.SKILL_PATHS["antigravity"] / "SKILL.md").is_file())
        self.assertTrue((self.home / self.SKILL_PATHS["codex"] / "SKILL.md").is_file())
        self.assertFalse((self.home / self.SKILL_PATHS["claude"]).exists())
        self.assertFalse((self.home / self.SKILL_PATHS["cursor"]).exists())

    def test_link_mode_symlinks_skill_without_writing_into_checkout(self) -> None:
        checkout_before = snapshot(ROOT / "skills")
        self.cli_ok("--link", "agy", "cursor")

        for host in ("antigravity", "cursor"):
            dest = self.home / self.SKILL_PATHS[host]
            self.assertTrue(dest.is_symlink(), host)
            self.assertEqual(dest.resolve(), (ROOT / "skills" / "mainline").resolve())
        self.assertEqual(checkout_before, snapshot(ROOT / "skills"))


class IdempotenceAndIsolationTests(InstallerCase):
    USER_RULES = (
        "# Personal Rules\n\n"
        "Keep answers direct.\n\n"
        "<!-- OTHER_GLOBAL_START -->\n"
        "Preserve this independent rule.\n"
        "<!-- OTHER_GLOBAL_END -->\n"
    )

    def test_repeated_installs_are_byte_identical_from_first_run(self) -> None:
        gemini = self.write(self.home / ".gemini" / "GEMINI.md", self.USER_RULES)
        codex = self.write(self.home / ".codex" / "AGENTS.md", self.USER_RULES)

        self.cli_ok("all")
        first = snapshot(self.home)
        self.cli_ok("all")
        second = snapshot(self.home)
        self.cli_ok("all")
        third = snapshot(self.home)

        self.assertEqual(first, second)
        self.assertEqual(second, third)

        for path in (gemini, codex):
            before, _inside, after = split_managed(path.read_text(encoding="utf-8"))
            self.assertEqual(before.rstrip("\n"), self.USER_RULES.rstrip("\n"))
            self.assertEqual(after.strip(), "")

    def test_middle_and_top_block_placements_stay_idempotent_and_preserve_neighbors(self) -> None:
        policy_block = self.cli_ok("policy").stdout
        sandwiched = "# Header\n\n" + policy_block + "\n# Footer\nStay intact.\n"
        path = self.write(self.home / ".gemini" / "GEMINI.md", sandwiched)

        self.cli_ok("agy")
        once = path.read_text(encoding="utf-8")
        self.cli_ok("agy")
        twice = path.read_text(encoding="utf-8")

        self.assertEqual(once, twice)
        before, _inside, after = split_managed(once)
        self.assertEqual(before.strip(), "# Header")
        self.assertEqual(after.strip(), "# Footer\nStay intact.")

    def test_policy_changes_preserve_neighbor_bytes_and_permissions(self) -> None:
        policy = self.home / ".claude/CLAUDE.md"
        policy.parent.mkdir()
        before = b"# My rules\r\n\r\n\r\n"
        after = b"\r\n\r\n# More rules\r\nKeep this spacing.  "
        stale = f"{POLICY_START}\r\nold\r\n{POLICY_END}\r\n".encode()
        policy.write_bytes(before + stale + after)
        policy.chmod(0o600)
        self.cli_ok("claude")
        self.assertEqual(policy.read_bytes(), before + self.cli_ok("policy").stdout.encode() + after)
        self.assertEqual(policy.stat().st_mode & 0o777, 0o600)
        self.cli_ok("uninstall", "claude")
        self.assertEqual(policy.read_bytes(), before + after)
        self.assertEqual(policy.stat().st_mode & 0o777, 0o600)

    def test_first_install_round_trips_user_file_without_final_newline(self) -> None:
        path = self.write(self.home / ".codex/AGENTS.md", "# Keep me\r\nLast line.  ")
        original = path.read_bytes()
        self.cli_ok("codex")
        self.cli_ok("refresh")
        self.cli_ok("uninstall", "codex")
        self.assertEqual(path.read_bytes(), original)


class OwnershipAndPreflightTests(InstallerCase):
    def test_invalid_source_markers_block_install_refresh_and_policy_but_not_removal(self) -> None:
        checkout = self.checkout_copy("1.0.0")
        self.cli_ok("codex", checkout=checkout)
        source = checkout / "policy/global.md"
        before = snapshot(self.home)
        for marker in (POLICY_END, f"Inline {POLICY_START}"):
            source.write_text(f"My rules.\n{marker}\n")
            for action in ("all", "refresh", "policy"):
                with self.subTest(marker=marker, action=action):
                    failed = self.cli(action, checkout=checkout)
                    self.assertEqual(failed.returncode, 1)
                    self.assertIn(str(source), failed.stderr)
                    self.assertEqual(failed.stdout, "")
                    self.assertEqual(snapshot(self.home), before)
        self.cli_ok("uninstall", "codex", checkout=checkout)

    def test_preflight_rejects_cross_host_aliases_and_nested_targets(self) -> None:
        checkout = self.checkout_copy("1.0.0")
        agents = self.home / ".agents"
        agents.mkdir()
        alias = self.home / "alias"
        alias.symlink_to(agents, target_is_directory=True)
        dest = agents / "skills/mainline"
        before = snapshot(self.home), snapshot(checkout)
        cases = [
            {"CODEX_HOME": str(dest)},
            {"CODEX_HOME": str(checkout / "skills/mainline")},
            {"CLAUDE_CONFIG_DIR": str(alias)},
            {"CLAUDE_CONFIG_DIR": str(dest / "nested")},
            {"CODEX_HOME": str(self.home / ".claude/skills/mainline")},
        ]
        if (self.home / ".AGENTS").exists():
            cases.append({"CODEX_HOME": str(dest.with_name("MAINLINE"))})
        for env in cases:
            with self.subTest(env=env):
                failed = self.cli("--link", "--force", "all", checkout=checkout, env_extra=env)
                self.assertEqual(failed.returncode, 1)
                self.assertIn("overlap", failed.stderr)
                self.assertEqual((snapshot(self.home), snapshot(checkout)), before)

    def test_policy_under_existing_skill_link_cannot_follow_a_retargeted_link(self) -> None:
        old, new = self.checkout_copy("1.0.0"), self.checkout_copy("2.0.0")
        self.cli_ok("--link", "codex", checkout=old)
        alias = self.home / "alias"
        alias.symlink_to(self.home / ".agents/skills/mainline", target_is_directory=True)
        env = {"CODEX_HOME": str(alias)}
        before = snapshot(self.home), snapshot(old), snapshot(new)
        for args in [("refresh",), ("uninstall", "codex")]:
            with self.subTest(args=args):
                failed = self.cli(*args, checkout=new, env_extra=env)
                self.assertEqual(failed.returncode, 1)
                self.assertIn("overlap", failed.stderr)
                self.assertEqual((snapshot(self.home), snapshot(old), snapshot(new)), before)

    def test_refuses_unmarked_or_modified_skill_dir_unless_forced(self) -> None:
        custom = self.home / ".gemini" / "config" / "skills" / "mainline"
        self.write(
            custom / "SKILL.md",
            "---\nname: mainline\ndescription: Use when testing.\n---\nCustom fork.\n",
        )
        self.write(custom / "notes.md", "Do not delete automatically.\n")
        before = snapshot(self.home)

        failed = self.cli("agy")
        self.assertEqual(failed.returncode, 1)
        self.assertEqual(before, snapshot(self.home))

        self.cli_ok("--force", "agy")
        self.assertFalse((custom / "notes.md").exists())
        self.assertTrue((custom / ".mainline-version").is_file())

    def test_force_never_replaces_own_source_via_parent_alias(self) -> None:
        checkout = self.checkout_copy("1.0.0")
        home = self.home / ".gemini"
        home.mkdir()
        (home / "config").symlink_to(checkout, target_is_directory=True)
        before = snapshot(checkout)
        failed = self.cli("--force", "codex", "agy", checkout=checkout)
        self.assertEqual(failed.returncode, 1)
        self.assertIn("overlaps the source", failed.stderr)
        self.assertEqual(snapshot(checkout), before)
        self.assertFalse((self.home / ".agents").exists())

    def test_managed_edits_survive_refresh_reinstall_and_uninstall(self) -> None:
        self.cli_ok("codex", "claude")
        skill = self.home / ".claude/skills/mainline/SKILL.md"
        skill.write_bytes(skill.read_bytes() + b"\nMy local edit.\n")
        before = snapshot(self.home)
        for args in [("refresh",), ("--link", "codex", "claude"), ("uninstall", "codex", "claude")]:
            with self.subTest(args=args):
                result = self.cli(*args)
                self.assertEqual(result.returncode, 1)
                self.assertIn("preserving local changes", result.stderr)
                self.assertEqual(snapshot(self.home), before)
        self.cli_ok("--force", "claude")
        self.assertEqual(skill.read_bytes(), (ROOT / "skills/mainline/SKILL.md").read_bytes())

    def test_copy_survives_an_upgrade_without_git_history(self) -> None:
        old = self.checkout_copy("0.1.0")
        skill = old / "skills/mainline/SKILL.md"
        skill.write_bytes(skill.read_bytes() + b"\nPrevious skill body.\n")
        self.cli_ok("codex", checkout=old)
        self.cli_ok("refresh", checkout=self.checkout_copy("0.2.0"))
        current = self.home / ".agents/skills/mainline/SKILL.md"
        self.assertEqual(current.read_bytes(), (ROOT / "skills/mainline/SKILL.md").read_bytes())

    def test_pre_checksum_copy_matches_release_contents_even_after_renumbering(self) -> None:
        repo = self.checkout_copy("5.0.0")
        source = repo / "skills/mainline/SKILL.md"
        current = source.read_bytes()
        source.write_bytes(current + b"\nPrior release.\n")
        self.cli_ok("codex", checkout=repo)
        dest = self.home / ".agents/skills/mainline"
        (dest / ".mainline-sha256").unlink()

        def git(*args: str) -> None:
            subprocess.run(["git", *args], cwd=repo, check=True, capture_output=True,
                           env={"HOME": str(self.home), "GIT_CONFIG_NOSYSTEM": "1",
                                "PATH": os.environ["PATH"]})

        git("init", "-q")
        git("add", "VERSION", "skills/mainline/SKILL.md")
        git("-c", "user.name=Test", "-c", "user.email=test@example.org", "commit", "-qm", "Release")
        git("tag", "v0.1.0")
        source.write_bytes(current)
        (repo / "VERSION").write_text("0.9.0\n")
        marker = dest / ".mainline-version"
        marker.write_text("5.1.0\n")
        self.assertEqual(self.cli("refresh", checkout=repo).returncode, 1)
        marker.write_text("5.0.0\n")
        self.cli_ok("refresh", checkout=repo)
        self.assertEqual((dest / "SKILL.md").read_bytes(), current)
        self.assertTrue((dest / ".mainline-sha256").is_file())

    def test_unverified_checksum_or_unmarked_edit_cannot_be_removed(self) -> None:
        self.cli_ok("codex")
        dest = self.home / ".agents/skills/mainline"
        record = dest / ".mainline-sha256"
        record.write_text("corrupt")
        before = snapshot(self.home)
        self.assertEqual(self.cli("refresh").returncode, 1)
        self.assertEqual(before, snapshot(self.home))
        record.unlink()
        self.cli_ok("refresh")
        record.unlink()
        skill = dest / "SKILL.md"
        skill.write_bytes(skill.read_bytes() + b"\nPrivate customization.\n")
        before = snapshot(self.home)
        self.assertEqual(self.cli("uninstall", "codex").returncode, 1)
        self.assertEqual(before, snapshot(self.home))

    def test_multi_host_preflight_aborts_before_any_partial_write(self) -> None:
        # Corrupt Claude's policy markers and confirm `all` writes nothing to Antigravity or Codex.
        self.write(self.home / ".claude" / "CLAUDE.md", f"{POLICY_START}\nunclosed\n")
        before = snapshot(self.home)

        failed = self.cli("all")
        self.assertEqual(failed.returncode, 1)
        self.assertEqual(before, snapshot(self.home))

    def test_late_policy_temp_conflict_leaves_every_host_untouched(self) -> None:
        old = self.checkout_copy("0.1.0")
        self.write(old / "policy/global.md", "Previous policy.\n")
        for args in [("all",), ("refresh",), ("uninstall", "all")]:
            with self.subTest(args=args):
                self.home = self.temp_dir("scenario")
                self.write(self.home / ".claude/CLAUDE.md", "Personal rules.\n")
                if args != ("all",):
                    self.cli_ok("all", checkout=old)
                stale = self.write(self.home / ".claude/.CLAUDE.md.mainline-tmp", "Unrelated file.\n")
                before = snapshot(self.home)
                failed = self.cli(*args)
                self.assertEqual(failed.returncode, 1)
                self.assertIn(str(stale), failed.stderr)
                self.assertEqual(snapshot(self.home), before)
                self.assertEqual(failed.stdout, "")

    def test_late_policy_write_failure_rolls_back_all_hosts(self) -> None:
        original_replace = os.replace
        for args in [("all",), ("refresh",), ("uninstall", "all")]:
            with self.subTest(args=args):
                self.home = self.temp_dir("scenario")
                policy = self.write(self.home / ".claude/CLAUDE.md", "Private rules.\n")
                if args != ("all",):
                    old = self.checkout_copy("0.1.0")
                    self.write(old / "policy/global.md", "Previous policy.\n")
                    self.cli_ok("--link", "agy", checkout=old)
                    self.cli_ok("codex", "claude", checkout=old)
                before = snapshot(self.home)
                injected = False

                def fail_once(src, dst):
                    nonlocal injected
                    if Path(dst) == policy and not injected:
                        injected = True
                        raise OSError("simulated policy write failure")
                    return original_replace(src, dst)

                env = {"HOME": str(self.home), "PATH": os.environ["PATH"]}
                with patch.dict(os.environ, env, clear=True), patch.object(os, "replace", fail_once), \
                     redirect_stdout(StringIO()) as output, self.assertRaisesRegex(OSError, "simulated"):
                    mainline.parse_and_run(list(args))
                self.assertTrue(injected)
                self.assertEqual(snapshot(self.home), before)
                self.assertEqual(output.getvalue(), "")

    def test_failed_rollback_keeps_original_for_recovery(self) -> None:
        self.write(self.home / ".agents/skills/mainline/notes.md", "My local notes.\n")
        original = Path.rename

        def fail_restore(src, dst):
            if src.name == "old":
                raise OSError("blocked restore")
            return original(src, dst)

        env = {"HOME": str(self.home), "PATH": os.environ["PATH"]}
        with patch.dict(os.environ, env, clear=True), patch.object(Path, "rename", fail_restore), \
             patch.object(os, "replace", side_effect=OSError("write failed")), \
             self.assertRaisesRegex(mainline.InstallError, "rollback failed.*blocked restore"):
            mainline.parse_and_run(["--force", "codex"])
        backup, = self.home.glob(".agents/skills/.mainline-*/old/notes.md")
        self.assertEqual(backup.read_text(), "My local notes.\n")

    def test_cleanup_error_reports_completed_install_and_leftovers(self) -> None:
        env = {"HOME": str(self.home), "PATH": os.environ["PATH"]}
        with patch.dict(os.environ, env, clear=True), \
             patch.object(mainline.shutil, "rmtree", side_effect=OSError("cleanup denied")), \
             redirect_stdout(StringIO()), redirect_stderr(StringIO()) as errors:
            self.assertEqual(mainline.parse_and_run(["codex"]), 0)
        self.assertIn("changes applied", errors.getvalue())
        self.assertIn("cleanup denied", errors.getvalue())
        self.assertTrue((self.home / ".agents/skills/mainline/SKILL.md").is_file())
        self.assertIn(POLICY_END, (self.home / ".codex/AGENTS.md").read_text())

    def test_failed_policy_verification_restores_forced_entry_and_user_file(self) -> None:
        self.write(self.home / ".agents/skills/mainline/notes.md", "My local notes.\n")
        policy = self.write(self.home / ".claude/CLAUDE.md", "# Keep this.\n")
        before = snapshot(self.home)
        original_replace = os.replace

        def corrupt_write(src, dst):
            original_replace(src, dst)
            if Path(dst) == policy and Path(src).name == ".CLAUDE.md.mainline-tmp":
                policy.write_bytes(b"incomplete")

        env = {"HOME": str(self.home), "PATH": os.environ["PATH"]}
        with patch.dict(os.environ, env, clear=True), patch.object(os, "replace", corrupt_write), \
             self.assertRaisesRegex(mainline.InstallError, "verification failed"):
            mainline.parse_and_run(["--force", "codex", "claude"])
        self.assertEqual(snapshot(self.home), before)


class RefreshAndUninstallTests(InstallerCase):
    def test_refresh_updates_only_installed_hosts_and_preserves_install_modes(self) -> None:
        empty_refresh = self.cli("refresh")
        self.assertEqual(empty_refresh.returncode, 1)

        older = self.checkout_copy("0.1.0")
        self.cli_ok("--link", "agy", checkout=older)
        self.cli_ok("--copy", "codex", checkout=older)

        # Refresh from the current checkout: agy stays a symlink (retargeted to ROOT),
        # codex stays a copy updated to the current version, claude & cursor remain uninstalled.
        self.cli_ok("refresh")

        agy_skill = self.home / ".gemini" / "config" / "skills" / "mainline"
        codex_skill = self.home / ".agents" / "skills" / "mainline"
        self.assertTrue(agy_skill.is_symlink())
        self.assertEqual(agy_skill.resolve(), (ROOT / "skills" / "mainline").resolve())
        self.assertFalse(codex_skill.is_symlink())
        self.assertEqual(
            (codex_skill / ".mainline-version").read_text(encoding="utf-8").strip(),
            (ROOT / "VERSION").read_text(encoding="utf-8").strip(),
        )
        self.assertFalse((self.home / ".claude").exists())
        self.assertFalse((self.home / ".cursor").exists())

    def test_uninstall_restores_user_rules_and_deletes_empty_policy_files(self) -> None:
        user_text = "# Keep me\n\nAlways test edge cases.\n"
        gemini = self.write(self.home / ".gemini" / "GEMINI.md", user_text)

        self.cli_ok("agy", "codex")
        self.assertTrue((self.home / ".codex" / "AGENTS.md").is_file())

        self.cli_ok("uninstall", "agy", "codex")

        self.assertEqual(gemini.read_text(encoding="utf-8"), user_text)
        self.assertFalse((self.home / ".gemini" / "config" / "skills" / "mainline").exists())
        self.assertFalse((self.home / ".codex" / "AGENTS.md").exists())
        self.assertFalse((self.home / ".agents" / "skills" / "mainline").exists())


class DoctorTests(InstallerCase):
    def test_clean_environment_and_fresh_install_report_zero_errors(self) -> None:
        project = self.temp_dir("project")
        code, report = self.doctor_json("--project", str(project))
        self.assertEqual(code, 0)
        self.assertEqual(report["summary"]["error"], 0)
        self.assertEqual(
            sum(1 for x in report["global"] if x["check"] == "host-disabled"), 4
        )

        self.cli_ok("agy", "codex")
        code, report = self.doctor_json("--project", str(project))
        self.assertEqual(code, 0)
        self.assertEqual(report["summary"]["error"], 0)

    def test_doctor_detects_global_policy_and_skill_drift(self) -> None:
        project = self.temp_dir("project")
        self.cli_ok("agy")
        policy_file = self.home / ".gemini" / "GEMINI.md"
        skill_file = self.home / ".gemini" / "config" / "skills" / "mainline" / "SKILL.md"

        original_policy = policy_file.read_text(encoding="utf-8")
        for broken_text, expected_check in (
            ("# Only user rules\n", "policy-missing"),
            (f"{POLICY_START}\nbroken\n", "policy-malformed"),
            (original_policy.replace(POLICY_END, f"- Drifted rule.\n{POLICY_END}", 1), "policy-drift"),
        ):
            with self.subTest(expected_check=expected_check):
                policy_file.write_text(broken_text, encoding="utf-8")
                code, report = self.doctor_json("--project", str(project))
                self.assertEqual(code, 1)
                checks = [x["check"] for x in report["global"] if x["severity"] == "error"]
                self.assertEqual(checks, [expected_check])
        policy_file.write_text(original_policy, encoding="utf-8")

        skill_file.write_text(skill_file.read_text(encoding="utf-8") + "\nDrift.\n", encoding="utf-8")
        code, report = self.doctor_json("--project", str(project))
        self.assertEqual(code, 1)
        self.assertEqual(
            [x["check"] for x in report["global"] if x["severity"] == "error"],
            ["skill-drift"],
        )

    def test_project_checks_require_zero_init_and_grade_links_accurately(self) -> None:
        project = self.temp_dir("project")
        # Plain project with no docs/project is completely clean without any init step.
        code, report = self.doctor_json("--project", str(project))
        self.assertEqual(code, 0)
        self.assertEqual(report["projects"][0]["findings"], [])

        # A nested document with neither entry is an error.
        self.write(project / "docs" / "project" / "discussions" / "topic.md", "# Topic\n")
        code, report = self.doctor_json("--project", str(project))
        self.assertEqual(code, 1)
        self.assertEqual(
            [(f["severity"], f["check"]) for f in report["projects"][0]["findings"]],
            [("error", "entry-missing")],
        )

        # Valid links, anchors, URLs, code examples, and missing runtime outputs (warn only).
        self.write(
            project / "docs" / "project" / "README.md",
            "# State\n\n"
            "- [Topic](discussions/topic.md#top)\n"
            "- [Via project root](../../docs/project/discussions/topic.md)\n"
            "- [Cleaned run](../../outputs/exp-01/README.md)\n"
            "- [Web](https://example.com/doc.md)\n"
            "- `[Inline](missing.md)`\n"
            "```md\n[Fenced](missing.md)\n```\n",
        )
        code, report = self.doctor_json("--project", str(project))
        self.assertEqual(code, 0)
        findings = report["projects"][0]["findings"]
        self.assertEqual([f["check"] for f in findings], ["missing-artifact-link"])
        self.assertEqual(findings[0]["severity"], "warn")

        # Broken tracked document link is an error, and doctor mutates nothing.
        self.write(
            project / "docs" / "project" / "README.md",
            "- [Broken](plans/missing-plan.md)\n",
        )
        before_project = snapshot(project)
        code, report = self.doctor_json("--project", str(project))
        self.assertEqual(code, 1)
        self.assertEqual(
            [f["check"] for f in report["projects"][0]["findings"]], ["dead-link"]
        )
        self.assertEqual(before_project, snapshot(project))

    TABLES = "| A | B |\n|:---|---:|\n| C | D |\n\nE | F\n---|---\nG | H\n"

    def test_mainline_resolves_sibling_and_parent_links_from_the_page(self) -> None:
        project = self.temp_dir("project")
        docs = project / "docs" / "project"
        self.write(project / "experiment-logs" / "foo.md", "# Result\n")
        self.write(docs / "DECISIONS.md", "# Choices\n")
        self.write(
            docs / "MAINLINE.md",
            self.TABLES + "\n[Result](../../experiment-logs/foo.md#score)\n"
            "[Local](DECISIONS.md)\n",
        )
        code, report = self.doctor_json("--project", str(project))
        self.assertEqual(code, 0)
        self.assertEqual(report["projects"][0]["findings"], [])

    def test_project_prefix_is_relative_to_each_page_even_if_a_root_match_exists(self) -> None:
        project = self.temp_dir("project")
        docs = project / "docs" / "project"
        self.write(docs / "DECISIONS.md", "# Choices\n")
        for name in ("MAINLINE.md", "README.md"):
            self.write(docs / name, self.TABLES + "[Choice](docs/project/DECISIONS.md)\n")
        before = snapshot(project)
        code, report = self.doctor_json("--project", str(project))
        self.assertEqual(code, 1)
        self.assertCountEqual(
            [(Path(f["path"]).name, f["check"]) for f in report["projects"][0]["findings"]],
            [("MAINLINE.md", "dead-link"), ("README.md", "dead-link")],
        )
        self.assertEqual(before, snapshot(project))
        self.write(docs / "docs" / "project" / "DECISIONS.md", "# Nested choices\n")
        code, report = self.doctor_json("--project", str(project))
        self.assertEqual(code, 0)
        self.assertEqual(report["projects"][0]["findings"], [])

    def test_both_entries_grade_missing_links_independently(self) -> None:
        project = self.temp_dir("workspace") / "project"
        docs = project / "docs" / "project"
        self.write(docs / "README.md", "[Missing](docs/project/gone.md)\n")
        self.write(
            docs / "MAINLINE.md",
            self.TABLES + "\n[Missing](../../experiment-logs/missing.md)\n"
            "[External](../../../absent.md) [Runtime](../../runs/gone.md)\n",
        )
        before = snapshot(project)
        code, report = self.doctor_json("--project", str(project))
        self.assertEqual(code, 1)
        self.assertCountEqual(
            [
                (Path(f["path"]).name, f["severity"], f["check"])
                for f in report["projects"][0]["findings"]
            ],
            [
                ("README.md", "error", "dead-link"),
                ("MAINLINE.md", "error", "dead-link"),
                ("MAINLINE.md", "warn", "missing-artifact-link"),
                ("MAINLINE.md", "warn", "missing-artifact-link"),
            ],
        )
        self.assertEqual(snapshot(project), before)

    def test_mainline_limits_and_tables_are_read_only_warnings(self) -> None:
        project = self.temp_dir("project")
        entry = project / "docs" / "project" / "MAINLINE.md"
        # Eight table letters, three characters in [字], and 1,989 more visible characters.
        body = (
            "---\ntitle: ignored\n---\n"
            "```md\n[Example](missing.md)\n```\n"
            "# > - **[字](https://example.org/paper(v2))**\n"
            + self.TABLES + "\n" + "文 " * 1989 + "\n"
        )
        body += "\n" * (55 - len(body.splitlines()))
        for case, text, expected in (
            ("at both limits", body, []),
            ("56 lines", body + "\n", ["mainline-too-long"]),
            ("2001 characters", body.replace("文", "文字", 1), ["mainline-too-long"]),
            ("one table", "A|B\n---|---\n1|2\n", ["mainline-missing-tables"]),
            ("fenced tables", "~~~md\n" + self.TABLES + "~~~\n", ["mainline-missing-tables"]),
        ):
            with self.subTest(case=case):
                self.write(entry, text)
                code, report = self.doctor_json("--project", str(project))
                self.assertEqual(code, 0)
                self.assertEqual(
                    [(f["severity"], f["check"]) for f in report["projects"][0]["findings"]],
                    [("warn", check) for check in expected],
                )
                self.assertEqual(entry.read_text(encoding="utf-8"), text)

    def test_default_doctor_checks_hosts_only_without_crawling_documents(self) -> None:
        docs = self.home / "Documents"
        self.write(docs / "ActiveProject" / "docs" / "project" / "README.md", "# Active\n")
        self.write(docs / "BrokenProject" / "docs" / "project" / "orphan.md", "# Orphan\n")

        self.cli_ok("agy")
        code, report = self.doctor_json()
        self.assertEqual(code, 0)
        self.assertEqual(report["summary"]["error"], 0)
        self.assertEqual(report["summary"]["projects"], 0)
        self.assertEqual(report["projects"], [])
        global_hosts = {item["host"] for item in report["global"]}
        self.assertEqual(global_hosts, {"antigravity", "codex", "claude", "cursor"})

        text_out = self.cli_ok("doctor").stdout
        self.assertIn("PROJECTS (0 checked, 0 with errors)", text_out)

    def test_default_doctor_checks_cwd_only_when_docs_project_exists(self) -> None:
        # Without cwd/docs/project, cwd is skipped cleanly.
        code, report = self.doctor_json()
        self.assertEqual(code, 0)
        self.assertEqual(report["projects"], [])

        # With a valid cwd/docs/project, default doctor checks cwd.
        self.write(self.workdir / "docs" / "project" / "README.md", "# Current Project\n")
        code, report = self.doctor_json()
        self.assertEqual(code, 0)
        self.assertEqual([p["path"] for p in report["projects"]], [str(self.workdir.resolve())])
        self.assertEqual(report["projects"][0]["findings"], [])

        # Broken link in cwd/docs/project is reported by default doctor.
        self.write(
            self.workdir / "docs" / "project" / "README.md",
            "- [Missing](plans/missing.md)\n",
        )
        code, report = self.doctor_json()
        self.assertEqual(code, 1)
        self.assertEqual([p["path"] for p in report["projects"]], [str(self.workdir.resolve())])
        self.assertEqual(
            [f["check"] for f in report["projects"][0]["findings"]], ["dead-link"]
        )

        # Explicit --project checks only that project, ignoring cwd.
        explicit = self.temp_dir("explicit-project")
        code, report = self.doctor_json("--project", str(explicit))
        self.assertEqual(code, 0)
        self.assertEqual([p["path"] for p in report["projects"]], [str(explicit.resolve())])
        self.assertEqual(report["projects"][0]["findings"], [])

        self.write(explicit / "docs" / "project" / "guides" / "setup.md", "# Setup\n")
        self.write(explicit / "docs" / "project" / "README.md", "- [Setup](guides/setup.md)\n")
        code, report = self.doctor_json("--project", str(explicit))
        self.assertEqual(code, 0)
        self.assertEqual([p["path"] for p in report["projects"]], [str(explicit.resolve())])
        self.assertEqual(report["projects"][0]["findings"], [])


class CommandLineValidationTests(InstallerCase):
    def assert_usage_error(self, *args: str) -> None:
        done = self.cli(*args)
        self.assertEqual(done.returncode, 2, f"args={args}\nstdout={done.stdout}\nstderr={done.stderr}")
        self.assertEqual(snapshot(self.home), {})

    def test_invalid_or_removed_arguments_exit_two_without_side_effects(self) -> None:
        self.assert_usage_error()
        self.assert_usage_error("unknown-host")
        self.assert_usage_error("all", "codex")
        self.assert_usage_error("refresh", "agy")
        self.assert_usage_error("--copy", "--link", "agy")
        self.assert_usage_error("init-project")
        self.assert_usage_error("--project-root", str(self.workdir), "init-project")
        self.assert_usage_error("doctor", "--unknown")
        self.assert_usage_error("doctor", "--project", str(self.workdir / "absent"))
        self.assert_usage_error("policy", "--unknown")
        self.assert_usage_error("uninstall")


if __name__ == "__main__":
    unittest.main()

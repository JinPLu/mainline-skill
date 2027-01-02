"""Behavior tests for 2-skill installation, legacy pruning, policy isolation, refresh, uninstall, and doctor."""

from __future__ import annotations

import hashlib
import json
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


SKILL_NAMES = ("mainline-discuss", "mainline-run")


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


class InstallAndParityTests(InstallerCase):
    SKILL_ROOTS = {
        "antigravity": ".gemini/config/skills",
        "codex": ".agents/skills",
        "claude": ".claude/skills",
        "cursor": ".cursor/skills",
        "opencode": ".config/opencode/skills",
    }
    POLICY_PATHS = {
        "antigravity": ".gemini/GEMINI.md",
        "codex": ".codex/AGENTS.md",
        "claude": ".claude/CLAUDE.md",
        "opencode": ".config/opencode/AGENTS.md",
    }

    def test_all_five_hosts_receive_both_skills_recursively_and_canonical_policy(self) -> None:
        self.cli_ok("all")

        expected_policy = self.cli_ok("policy").stdout
        expected_run_files = [
            "SKILL.md",
            "scripts/check_goal.py",
            "references/hosts.md",
            "references/peer-cli.md",
        ]

        for host, rel_root in self.SKILL_ROOTS.items():
            for skill_name in SKILL_NAMES:
                skill_dir = self.home / rel_root / skill_name
                self.assertEqual(
                    (skill_dir / "SKILL.md").read_bytes(),
                    (ROOT / "skills" / skill_name / "SKILL.md").read_bytes(),
                    f"{host}/{skill_name}",
                )
                self.assertTrue((skill_dir / ".mainline-version").is_file(), f"{host}/{skill_name}")
                self.assertTrue((skill_dir / ".mainline-sha256").is_file(), f"{host}/{skill_name}")

            run_dir = self.home / rel_root / "mainline-run"
            for rel in expected_run_files:
                self.assertEqual(
                    (run_dir / rel).read_bytes(),
                    (ROOT / "skills" / "mainline-run" / rel).read_bytes(),
                    f"{host}/mainline-run/{rel}",
                )

        for host, rel_policy in self.POLICY_PATHS.items():
            text = (self.home / rel_policy).read_text(encoding="utf-8")
            self.assertEqual(text, expected_policy, host)

    def test_agy_alias_and_multi_host_selection_only_touch_requested_hosts(self) -> None:
        self.cli_ok("agy", "codex")

        for skill_name in SKILL_NAMES:
            self.assertTrue((self.home / self.SKILL_ROOTS["antigravity"] / skill_name / "SKILL.md").is_file())
            self.assertTrue((self.home / self.SKILL_ROOTS["codex"] / skill_name / "SKILL.md").is_file())
        self.assertFalse((self.home / self.SKILL_ROOTS["claude"]).exists())
        self.assertFalse((self.home / self.SKILL_ROOTS["cursor"]).exists())
        self.assertFalse((self.home / self.SKILL_ROOTS["opencode"]).exists())

    def test_opencode_respects_xdg_config_home_preserves_other_blocks_and_prunes_legacy(self) -> None:
        xdg = self.home / "custom-xdg"
        oc_root = xdg / "opencode" / "skills"
        oc_policy = self.write(
            xdg / "opencode" / "AGENTS.md",
            "<!-- CODEGRAPH_START -->\nKeep codegraph rules.\n<!-- CODEGRAPH_END -->\n",
        )
        # Seed a pristine legacy long-run directory and an unrelated sibling skill.
        legacy_lr = oc_root / "long-run"
        legacy_lr.mkdir(parents=True)
        lr_body = b"---\nname: long-run\ndescription: Use when running overnight.\n---\nLegacy.\n"
        (legacy_lr / "SKILL.md").write_bytes(lr_body)
        (legacy_lr / ".long-run-files.json").write_text(
            json.dumps({"SKILL.md": sha256_bytes(lr_body)}) + "\n", encoding="utf-8"
        )
        sibling = self.write(oc_root / "clear-eyed-review" / "SKILL.md", "---\nname: clear-eyed-review\n---\nKeep.\n")

        env = {"XDG_CONFIG_HOME": str(xdg)}
        done = self.cli_ok("opencode", env_extra=env)
        self.assertIn("pruned legacy long-run", done.stdout)
        self.assertFalse(legacy_lr.exists())
        self.assertEqual(sibling.read_text(encoding="utf-8"), "---\nname: clear-eyed-review\n---\nKeep.\n")
        for skill_name in SKILL_NAMES:
            self.assertTrue((oc_root / skill_name / "SKILL.md").is_file())
        before, _inside, after = split_managed(oc_policy.read_text(encoding="utf-8"))
        self.assertIn("Keep codegraph rules.", before)
        self.assertEqual(after.strip(), "")

        # Refresh updates opencode cleanly and uninstall restores AGENTS.md byte-for-byte.
        self.cli_ok("refresh", env_extra=env)
        self.cli_ok("uninstall", "opencode", env_extra=env)
        self.assertEqual(
            oc_policy.read_text(encoding="utf-8"),
            "<!-- CODEGRAPH_START -->\nKeep codegraph rules.\n<!-- CODEGRAPH_END -->\n",
        )
        for skill_name in SKILL_NAMES:
            self.assertFalse((oc_root / skill_name).exists())

    def test_link_mode_symlinks_both_skills_without_writing_into_checkout(self) -> None:
        checkout_before = snapshot(ROOT / "skills")
        self.cli_ok("--link", "agy", "cursor")

        for host in ("antigravity", "cursor"):
            for skill_name in SKILL_NAMES:
                dest = self.home / self.SKILL_ROOTS[host] / skill_name
                self.assertTrue(dest.is_symlink(), f"{host}/{skill_name}")
                self.assertEqual(dest.resolve(), (ROOT / "skills" / skill_name).resolve())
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


class LegacyPruningAndMigrationTests(InstallerCase):
    def make_pristine_legacy_mainline(self, skill_root: Path, *, symlink_target: Path | None = None) -> Path:
        dest = skill_root / "mainline"
        dest.parent.mkdir(parents=True, exist_ok=True)
        if symlink_target is not None:
            dest.symlink_to(symlink_target)
            return dest
        body = b"---\nname: mainline\ndescription: Use when testing legacy.\n---\nLegacy body.\n"
        dest.mkdir()
        (dest / "SKILL.md").write_bytes(body)
        (dest / ".mainline-version").write_text("0.8.2\n", encoding="utf-8")
        (dest / ".mainline-sha256").write_text(sha256_bytes(body) + "\n", encoding="ascii")
        return dest

    def make_pristine_legacy_long_run(self, skill_root: Path, *, symlink_target: Path | None = None) -> Path:
        dest = skill_root / "long-run"
        dest.parent.mkdir(parents=True, exist_ok=True)
        if symlink_target is not None:
            dest.symlink_to(symlink_target)
            return dest
        files = {
            "SKILL.md": b"---\nname: long-run\ndescription: Use when running overnight.\n---\nOld long run.\n",
            "references/hosts.md": b"# Hosts\n",
            "scripts/check_goal.py": b"print('ok')\n",
        }
        manifest = {}
        for rel, data in files.items():
            path = dest / rel
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
            manifest[rel] = sha256_bytes(data)
        (dest / ".long-run-files.json").write_text(json.dumps(manifest, sort_keys=True) + "\n", encoding="utf-8")
        return dest

    def test_install_and_refresh_prune_pristine_legacy_skills_without_touching_clear_eyed(self) -> None:
        codex_root = self.home / ".agents/skills"
        agy_root = self.home / ".gemini/config/skills"

        # Pristine copied legacy mainline + long-run on codex.
        legacy_m = self.make_pristine_legacy_mainline(codex_root)
        legacy_lr = self.make_pristine_legacy_long_run(codex_root)
        self.write(self.home / ".codex/AGENTS.md", f"{POLICY_START}\nold policy\n{POLICY_END}\n")

        # Symlinked legacy mainline + long-run on agy.
        fake_src = self.temp_dir("old-repos")
        old_m_src = fake_src / "mainline-skill/skills/mainline"
        old_lr_src = fake_src / "long-run-skill/skills/long-run"
        old_m_src.mkdir(parents=True)
        old_lr_src.mkdir(parents=True)
        agy_legacy_m = self.make_pristine_legacy_mainline(agy_root, symlink_target=old_m_src)
        agy_legacy_lr = self.make_pristine_legacy_long_run(agy_root, symlink_target=old_lr_src)

        # Sibling clear-eyed skills must NEVER be touched.
        ce_read = self.write(codex_root / "clear-eyed-reading/SKILL.md", "---\nname: clear-eyed-reading\n---\nKeep.\n")
        ce_rev = self.write(agy_root / "clear-eyed-review/SKILL.md", "---\nname: clear-eyed-review\n---\nKeep.\n")

        # `refresh` discovers both hosts via legacy mainline / policy and preserves copy vs link mode!
        done = self.cli_ok("refresh")
        self.assertIn("pruned legacy mainline", done.stdout)
        self.assertIn("pruned legacy long-run", done.stdout)

        # Both legacy dirs/symlinks are gone on both hosts.
        for path in (legacy_m, legacy_lr, agy_legacy_m, agy_legacy_lr):
            self.assertFalse(path.exists() or path.is_symlink(), path)

        # Codex received copy installs; agy preserved symlink mode!
        for skill_name in SKILL_NAMES:
            codex_dest = codex_root / skill_name
            agy_dest = agy_root / skill_name
            self.assertTrue(codex_dest.is_dir() and not codex_dest.is_symlink())
            self.assertTrue(agy_dest.is_symlink())
            self.assertEqual(agy_dest.resolve(), (ROOT / "skills" / skill_name).resolve())

        # Sibling clear-eyed skills untouched; old symlink targets untouched.
        self.assertEqual(ce_read.read_text(encoding="utf-8"), "---\nname: clear-eyed-reading\n---\nKeep.\n")
        self.assertEqual(ce_rev.read_text(encoding="utf-8"), "---\nname: clear-eyed-review\n---\nKeep.\n")
        self.assertTrue(old_m_src.is_dir())
        self.assertTrue(old_lr_src.is_dir())

        # Doctor is completely clean with 0 errors and 0 warnings.
        code, report = self.doctor_json()
        self.assertEqual(code, 0)
        self.assertEqual(report["summary"]["error"], 0)
        self.assertEqual(report["summary"]["warn"], 0)

    def test_modified_or_unmarked_legacy_skills_are_preserved(self) -> None:
        claude_root = self.home / ".claude/skills"
        codex_root = self.home / ".agents/skills"

        # Modified legacy mainline (extra personal note) + modified long-run (edited SKILL.md).
        mod_m = self.make_pristine_legacy_mainline(claude_root)
        self.write(mod_m / "personal-notes.md", "Keep my notes!\n")
        mod_lr = self.make_pristine_legacy_long_run(claude_root)
        (mod_lr / "SKILL.md").write_bytes((mod_lr / "SKILL.md").read_bytes() + b"\nMy edit.\n")

        # Unmarked legacy dirs (no markers/manifest) and foreign symlink on codex.
        unmarked_m = self.write(codex_root / "mainline/SKILL.md", "---\nname: mainline\n---\nCustom.\n").parent
        foreign_target = self.temp_dir("custom-lr")
        foreign_lr = codex_root / "long-run"
        foreign_lr.symlink_to(foreign_target)

        done = self.cli_ok("claude", "codex")
        self.assertIn("kept non-managed or modified legacy mainline", done.stdout)
        self.assertIn("kept non-managed or modified legacy long-run", done.stdout)

        # All four modified/unmarked/foreign legacy entries remain intact!
        self.assertTrue((mod_m / "personal-notes.md").is_file())
        self.assertIn(b"My edit.", (mod_lr / "SKILL.md").read_bytes())
        self.assertTrue((unmarked_m / "SKILL.md").is_file())
        self.assertTrue(foreign_lr.is_symlink() and foreign_lr.resolve() == foreign_target)

        # New skills were still installed cleanly, and doctor warns (does not error) about legacy dirs.
        code, report = self.doctor_json()
        self.assertEqual(code, 0)
        warns = [x["check"] for x in report["global"] if x["severity"] == "warn"]
        self.assertEqual(warns.count("legacy-skill-present"), 4)

    def test_rollback_restores_pruned_legacy_skills_on_late_failure(self) -> None:
        claude_root = self.home / ".claude/skills"
        self.make_pristine_legacy_mainline(claude_root)
        self.make_pristine_legacy_long_run(claude_root)
        policy = self.write(self.home / ".claude/CLAUDE.md", "# Private\n")
        before = snapshot(self.home)

        original_replace = os.replace

        def fail_policy(src, dst):
            if Path(dst) == policy:
                raise OSError("simulated failure after pruning")
            return original_replace(src, dst)

        env = {"HOME": str(self.home), "PATH": os.environ["PATH"]}
        with patch.dict(os.environ, env, clear=True), patch.object(os, "replace", fail_policy), \
             redirect_stdout(StringIO()), self.assertRaisesRegex(OSError, "simulated failure"):
            mainline.parse_and_run(["claude"])
        self.assertEqual(snapshot(self.home), before)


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
        dest = agents / "skills/mainline-discuss"
        before = snapshot(self.home), snapshot(checkout)
        cases = [
            {"CODEX_HOME": str(dest)},
            {"CODEX_HOME": str(checkout / "skills/mainline-discuss")},
            {"CODEX_HOME": str(checkout / "skills/mainline-run")},
            {"CLAUDE_CONFIG_DIR": str(alias)},
            {"CLAUDE_CONFIG_DIR": str(dest / "nested")},
            {"CODEX_HOME": str(self.home / ".claude/skills/mainline-run")},
            {"XDG_CONFIG_HOME": str(dest)},
        ]
        if (self.home / ".AGENTS").exists():
            cases.append({"CODEX_HOME": str(dest.with_name("MAINLINE-DISCUSS"))})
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
        alias.symlink_to(self.home / ".agents/skills/mainline-discuss", target_is_directory=True)
        env = {"CODEX_HOME": str(alias)}
        before = snapshot(self.home), snapshot(old), snapshot(new)
        for args in [("refresh",), ("uninstall", "codex")]:
            with self.subTest(args=args):
                failed = self.cli(*args, checkout=new, env_extra=env)
                self.assertEqual(failed.returncode, 1)
                self.assertIn("overlap", failed.stderr)
                self.assertEqual((snapshot(self.home), snapshot(old), snapshot(new)), before)

    def test_refuses_unmarked_or_modified_skill_dir_unless_forced(self) -> None:
        custom = self.home / ".gemini" / "config" / "skills" / "mainline-discuss"
        self.write(
            custom / "SKILL.md",
            "---\nname: mainline-discuss\ndescription: Use when testing.\n---\nCustom fork.\n",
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

    def test_managed_edits_to_nested_files_survive_refresh_reinstall_and_uninstall(self) -> None:
        self.cli_ok("codex", "claude")
        nested = self.home / ".claude/skills/mainline-run/references/hosts.md"
        nested.write_bytes(nested.read_bytes() + b"\nMy local edit.\n")
        before = snapshot(self.home)
        for args in [("refresh",), ("--link", "codex", "claude"), ("uninstall", "codex", "claude")]:
            with self.subTest(args=args):
                result = self.cli(*args)
                self.assertEqual(result.returncode, 1)
                self.assertIn("preserving local changes", result.stderr)
                self.assertEqual(snapshot(self.home), before)
        self.cli_ok("--force", "claude")
        self.assertEqual(
            nested.read_bytes(),
            (ROOT / "skills/mainline-run/references/hosts.md").read_bytes(),
        )

    def test_copy_survives_an_upgrade_without_git_history(self) -> None:
        old = self.checkout_copy("0.1.0")
        skill = old / "skills/mainline-discuss/SKILL.md"
        skill.write_bytes(skill.read_bytes() + b"\nPrevious skill body.\n")
        self.cli_ok("codex", checkout=old)
        self.cli_ok("refresh", checkout=self.checkout_copy("0.2.0"))
        current = self.home / ".agents/skills/mainline-discuss/SKILL.md"
        self.assertEqual(current.read_bytes(), (ROOT / "skills/mainline-discuss/SKILL.md").read_bytes())

    def test_pre_checksum_copy_matches_release_contents_even_after_renumbering(self) -> None:
        repo = self.checkout_copy("5.0.0")
        source = repo / "skills/mainline-discuss/SKILL.md"
        current = source.read_bytes()
        source.write_bytes(current + b"\nPrior release.\n")
        self.cli_ok("codex", checkout=repo)
        dest = self.home / ".agents/skills/mainline-discuss"
        (dest / ".mainline-sha256").unlink()

        def git(*args: str) -> None:
            subprocess.run(
                ["git", *args],
                cwd=repo,
                check=True,
                capture_output=True,
                env={"HOME": str(self.home), "GIT_CONFIG_NOSYSTEM": "1", "PATH": os.environ["PATH"]},
            )

        git("init", "-q")
        git("add", "VERSION", "skills/mainline-discuss/SKILL.md")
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
        dest = self.home / ".agents/skills/mainline-discuss"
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
        self.write(self.home / ".agents/skills/mainline-discuss/notes.md", "My local notes.\n")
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
        self.assertTrue((self.home / ".agents/skills/mainline-discuss/SKILL.md").is_file())
        self.assertTrue((self.home / ".agents/skills/mainline-run/SKILL.md").is_file())
        self.assertIn(POLICY_END, (self.home / ".codex/AGENTS.md").read_text())

    def test_failed_policy_verification_restores_forced_entry_and_user_file(self) -> None:
        self.write(self.home / ".agents/skills/mainline-discuss/notes.md", "My local notes.\n")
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

        self.cli_ok("refresh")

        for skill_name in SKILL_NAMES:
            agy_skill = self.home / ".gemini" / "config" / "skills" / skill_name
            codex_skill = self.home / ".agents" / "skills" / skill_name
            self.assertTrue(agy_skill.is_symlink())
            self.assertEqual(agy_skill.resolve(), (ROOT / "skills" / skill_name).resolve())
            self.assertFalse(codex_skill.is_symlink())
            self.assertEqual(
                (codex_skill / ".mainline-version").read_text(encoding="utf-8").strip(),
                (ROOT / "VERSION").read_text(encoding="utf-8").strip(),
            )
        self.assertFalse((self.home / ".claude").exists())
        self.assertFalse((self.home / ".cursor").exists())
        self.assertFalse((self.home / ".config" / "opencode").exists())

    def test_uninstall_restores_user_rules_and_deletes_empty_policy_files(self) -> None:
        user_text = "# Keep me\n\nAlways test edge cases.\n"
        gemini = self.write(self.home / ".gemini" / "GEMINI.md", user_text)

        self.cli_ok("agy", "codex")
        self.assertTrue((self.home / ".codex" / "AGENTS.md").is_file())

        self.cli_ok("uninstall", "agy", "codex")

        self.assertEqual(gemini.read_text(encoding="utf-8"), user_text)
        for skill_name in SKILL_NAMES:
            self.assertFalse((self.home / ".gemini" / "config" / "skills" / skill_name).exists())
            self.assertFalse((self.home / ".agents" / "skills" / skill_name).exists())
        self.assertFalse((self.home / ".codex" / "AGENTS.md").exists())


class DoctorTests(InstallerCase):
    def test_clean_environment_and_fresh_install_report_zero_errors(self) -> None:
        project = self.temp_dir("project")
        code, report = self.doctor_json("--project", str(project))
        self.assertEqual(code, 0)
        self.assertEqual(report["summary"]["error"], 0)
        self.assertEqual(
            sum(1 for x in report["global"] if x["check"] == "host-disabled"), 5
        )

        self.cli_ok("agy", "codex")
        code, report = self.doctor_json("--project", str(project))
        self.assertEqual(code, 0)
        self.assertEqual(report["summary"]["error"], 0)
        ok_skills = [(x["host"], x["skill"]) for x in report["global"] if x["check"] == "skill-ok"]
        self.assertCountEqual(
            ok_skills,
            [
                ("antigravity", "mainline-discuss"),
                ("antigravity", "mainline-run"),
                ("codex", "mainline-discuss"),
                ("codex", "mainline-run"),
            ],
        )

    def test_doctor_detects_global_policy_and_multi_skill_drift(self) -> None:
        project = self.temp_dir("project")
        self.cli_ok("agy")
        policy_file = self.home / ".gemini" / "GEMINI.md"
        nested_file = self.home / ".gemini" / "config" / "skills" / "mainline-run" / "references" / "peer-cli.md"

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

        nested_file.write_text(nested_file.read_text(encoding="utf-8") + "\nDrift.\n", encoding="utf-8")
        code, report = self.doctor_json("--project", str(project))
        self.assertEqual(code, 1)
        self.assertEqual(
            [(x["check"], x.get("skill")) for x in report["global"] if x["severity"] == "error"],
            [("skill-drift", "mainline-run")],
        )

    def test_project_checks_require_zero_init_and_grade_links_accurately(self) -> None:
        project = self.temp_dir("project")
        code, report = self.doctor_json("--project", str(project))
        self.assertEqual(code, 0)
        self.assertEqual(report["projects"][0]["findings"], [])

        self.write(project / "docs" / "project" / "discussions" / "topic.md", "# Topic\n")
        code, report = self.doctor_json("--project", str(project))
        self.assertEqual(code, 1)
        self.assertEqual(
            [(f["severity"], f["check"]) for f in report["projects"][0]["findings"]],
            [("error", "entry-missing")],
        )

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
        self.assertEqual(global_hosts, {"antigravity", "codex", "claude", "cursor", "opencode"})

        text_out = self.cli_ok("doctor").stdout
        self.assertIn("PROJECTS (0 checked, 0 with errors)", text_out)

    def test_default_doctor_checks_cwd_only_when_docs_project_exists(self) -> None:
        code, report = self.doctor_json()
        self.assertEqual(code, 0)
        self.assertEqual(report["projects"], [])

        self.write(self.workdir / "docs" / "project" / "README.md", "# Current Project\n")
        code, report = self.doctor_json()
        self.assertEqual(code, 0)
        self.assertEqual([p["path"] for p in report["projects"]], [str(self.workdir.resolve())])
        self.assertEqual(report["projects"][0]["findings"], [])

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

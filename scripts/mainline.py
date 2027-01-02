#!/usr/bin/env python3
"""Install, refresh, uninstall, or inspect Mainline Skill across agent hosts."""

from __future__ import annotations

import sys

sys.dont_write_bytecode = True

import hashlib
import json
import os
import re
import shutil
import stat
import subprocess
import tempfile
from contextlib import ExitStack
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import unquote, urlsplit

REPO_ROOT = Path(__file__).resolve().parent.parent
SKILL_NAMES = ("mainline-discuss", "mainline-run")
LEGACY_MAINLINE_NAME = "mainline"
LEGACY_LONG_RUN_NAME = "long-run"
LEGACY_PRUNE_NAMES = (LEGACY_MAINLINE_NAME, LEGACY_LONG_RUN_NAME)
POLICY_SOURCE = REPO_ROOT / "policy" / "global.md"
VERSION_FILE = REPO_ROOT / "VERSION"
SKILL_VERSION_MARKER = ".mainline-version"
SKILL_CHECKSUM = ".mainline-sha256"
LONG_RUN_MANIFEST = ".long-run-files.json"

POLICY_START = "<!-- MAINLINE_GLOBAL_START -->"
POLICY_END = "<!-- MAINLINE_GLOBAL_END -->"

HOST_ORDER = ("antigravity", "codex", "claude", "cursor", "opencode")
HOST_ALIASES = {
    "agy": "antigravity",
    "antigravity": "antigravity",
    "codex": "codex",
    "claude": "claude",
    "cursor": "cursor",
    "opencode": "opencode",
}

SEVERITY_ORDER = {"error": 0, "warn": 1, "info": 2}
EPHEMERAL_LINK_SEGMENTS = {
    "outputs",
    "artifacts",
    "log",
    "logs",
    "tmp",
    "runs",
    "build",
    "dist",
}
MARKDOWN_LINK_RE = re.compile(
    r'(\[[^\]]*\])\(\s*(?:<([^>]+)>|((?:[^\s()]|\([^()\s]*\))+))(?:\s+"[^"\n]*")?\s*\)'
)
SHA256_RE = re.compile(r"^[0-9a-f]{64}$")

USAGE_TEXT = """Usage:
  ./install.sh [--copy|--link] [--force] <host>...
  ./install.sh [--copy|--link] [--force] all|refresh
  ./install.sh uninstall <host>...|all
  ./install.sh policy [--clipboard]
  ./install.sh doctor [--project PATH] [--json]

Hosts:
  antigravity, agy   ~/.gemini/config/skills + ~/.gemini/GEMINI.md
  codex              ~/.agents/skills + $CODEX_HOME/AGENTS.md
  claude             ~/.claude/skills + ~/.claude/CLAUDE.md
  cursor             ~/.cursor/skills (activate policy via `policy --clipboard`)
  opencode           $XDG_CONFIG_HOME/opencode/skills + .../AGENTS.md

Commands:
  <host>...          Install or update mainline-discuss & mainline-run on named host(s)
  all                Install or update both Skills on all five hosts
  refresh            Update only hosts where Mainline Skill is already installed
  uninstall          Remove mainline-discuss, mainline-run, and the managed policy block
  policy             Print (or copy with --clipboard) the canonical policy block
  doctor             Read-only check of installed hosts (and current directory / --project PATH when docs/project/ exists)

Options:
  --copy             Copy Skill files (default for new installs)
  --link             Symlink Skill directories to this checkout
  --force            Replace existing unmarked mainline-discuss / mainline-run entries
"""


class InstallError(RuntimeError):
    """Operational or validation failure (exits 1)."""


class UsageError(RuntimeError):
    """Invalid command-line invocation (exits 2)."""


@dataclass(frozen=True)
class HostSpec:
    name: str
    skill_root: Path
    policy_path: Path | None


def skill_source(skill_name: str) -> Path:
    return REPO_ROOT / "skills" / skill_name


def opencode_config_dir(home: Path) -> Path:
    xdg = os.environ.get("XDG_CONFIG_HOME", "").strip()
    base = Path(xdg).expanduser() if xdg else home / ".config"
    return base / "opencode"


def host_specs() -> dict[str, HostSpec]:
    home = Path.home()
    gemini_home = Path(os.environ.get("GEMINI_HOME", home / ".gemini"))
    codex_home = Path(os.environ.get("CODEX_HOME", home / ".codex"))
    claude_home = Path(os.environ.get("CLAUDE_CONFIG_DIR", home / ".claude"))
    opencode_home = opencode_config_dir(home)
    return {
        "antigravity": HostSpec(
            name="antigravity",
            skill_root=gemini_home / "config" / "skills",
            policy_path=gemini_home / "GEMINI.md",
        ),
        "codex": HostSpec(
            name="codex",
            skill_root=home / ".agents" / "skills",
            policy_path=codex_home / "AGENTS.md",
        ),
        "claude": HostSpec(
            name="claude",
            skill_root=claude_home / "skills",
            policy_path=claude_home / "CLAUDE.md",
        ),
        "cursor": HostSpec(
            name="cursor",
            skill_root=home / ".cursor" / "skills",
            policy_path=None,
        ),
        "opencode": HostSpec(
            name="opencode",
            skill_root=opencode_home / "skills",
            policy_path=opencode_home / "AGENTS.md",
        ),
    }


def repo_version() -> str:
    try:
        return VERSION_FILE.read_text(encoding="utf-8").strip() or "unknown"
    except OSError as exc:
        raise InstallError(f"cannot read {VERSION_FILE}: {exc}") from exc


def canonical_policy_block() -> str:
    if not POLICY_SOURCE.is_file():
        raise InstallError(f"missing policy source: {POLICY_SOURCE}")
    body = POLICY_SOURCE.read_text(encoding="utf-8").strip()
    if not body:
        raise InstallError(f"policy source is empty: {POLICY_SOURCE}")
    block = f"{POLICY_START}\n{body}\n{POLICY_END}\n"
    locate_policy_markers(block, str(POLICY_SOURCE))
    return block


def check_writable_target(path: Path, label: str) -> None:
    if path.is_symlink():
        raise InstallError(f"{label} must not be a symlink: {path}")
    if path.exists():
        info = path.lstat()
        if not stat.S_ISREG(info.st_mode):
            raise InstallError(f"{label} is not a regular file: {path}")
        if not os.access(path, os.R_OK | os.W_OK):
            raise InstallError(f"{label} is not readable and writable: {path}")

    parent = path.parent
    while not parent.exists() and parent != parent.parent:
        parent = parent.parent
    if not parent.is_dir():
        raise InstallError(f"{label} parent is not a directory: {parent}")
    if not os.access(parent, os.W_OK | os.X_OK):
        raise InstallError(f"{label} parent is not writable: {parent}")


def check_writable_dir(directory: Path, label: str) -> None:
    if directory.is_symlink():
        raise InstallError(f"{label} must not be a symlink: {directory}")
    if directory.exists():
        if not directory.is_dir():
            raise InstallError(f"{label} is not a directory: {directory}")
        if not os.access(directory, os.W_OK | os.X_OK):
            raise InstallError(f"{label} is not writable: {directory}")
        return

    parent = directory.parent
    while not parent.exists() and parent != parent.parent:
        parent = parent.parent
    if not parent.is_dir() or not os.access(parent, os.W_OK | os.X_OK):
        raise InstallError(f"{label} ancestor is not writable: {parent}")


def check_removable_tree(dest: Path) -> None:
    if dest.is_dir() and not dest.is_symlink():
        for current, dirs, _files in os.walk(dest, followlinks=False):
            here = Path(current)
            if not os.access(here, os.W_OK | os.X_OK):
                raise InstallError(f"cannot replace non-writable directory: {here}")
            for d in dirs:
                sub = here / d
                if not sub.is_symlink() and not os.access(sub, os.W_OK | os.X_OK):
                    raise InstallError(f"cannot replace non-writable directory: {sub}")


# ---- Policy block parsing & editing ----------------------------------------


def locate_policy_markers(text: str, label: str) -> tuple[list[str], int, int] | None:
    lines = text.splitlines(keepends=True)
    starts = [i for i, line in enumerate(lines) if line.rstrip("\r\n") == POLICY_START]
    ends = [i for i, line in enumerate(lines) if line.rstrip("\r\n") == POLICY_END]
    raw_starts = text.count(POLICY_START)
    raw_ends = text.count(POLICY_END)
    if (
        raw_starts != len(starts)
        or raw_ends != len(ends)
        or len(starts) != len(ends)
        or len(starts) > 1
    ):
        raise InstallError(f"malformed policy markers in {label}")
    if not starts:
        return None
    if starts[0] > ends[0]:
        raise InstallError(f"policy end marker precedes start marker in {label}")
    return lines, starts[0], ends[0]


def edit_policy_block(text: str, block: str, label: str) -> str:
    """Replace or remove just the marked lines, preserving all neighboring bytes."""
    located = locate_policy_markers(text, label)
    if located is None:
        # A file without a final newline must stay byte-identical after uninstall.
        return text + block if text.endswith(("\n", "\r")) else block + text
    lines, start, end = located
    return "".join(lines[:start]) + block + "".join(lines[end + 1 :])


def inspect_policy_status(path: Path, expected_block: str) -> str:
    if path.is_symlink() or (path.exists() and not path.is_file()):
        return "malformed"
    if not path.is_file():
        return "missing"
    try:
        text = path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        return "malformed"
    try:
        located = locate_policy_markers(text, str(path))
    except InstallError:
        return "malformed"
    if located is None:
        return "missing"
    lines, start_idx, end_idx = located
    actual = "".join(lines[start_idx : end_idx + 1])
    if not actual.endswith("\n"):
        actual += "\n"
    return "current" if actual == expected_block else "drift"


# ---- Skill ownership, tree hashing & legacy pruning ------------------------


def frontmatter_skill_name(skill_md: Path) -> str | None:
    try:
        lines = skill_md.read_text(encoding="utf-8").splitlines()
    except (OSError, UnicodeDecodeError):
        return None
    if not lines or lines[0].strip() != "---":
        return None
    for line in lines[1:]:
        stripped = line.strip()
        if stripped == "---":
            break
        if stripped.startswith("name:"):
            return stripped.split(":", 1)[1].strip()
    return None


def collect_skill_tree(
    root: Path,
    *,
    ignore_names: set[str] | None = None,
) -> tuple[dict[str, bytes], list[str]] | None:
    """Walk a skill directory without following symlinks; reject symlinks or special files."""
    files: dict[str, bytes] = {}
    dirs_seen: list[str] = []
    skipped = ignore_names or set()
    for current, dirs, filenames in os.walk(root, followlinks=False):
        here = Path(current)
        kept_dirs: list[str] = []
        for d in sorted(dirs):
            if d == "__pycache__":
                continue
            sub = here / d
            if sub.is_symlink():
                return None
            kept_dirs.append(d)
            dirs_seen.append(sub.relative_to(root).as_posix())
        dirs[:] = kept_dirs
        for name in sorted(filenames):
            if name == ".DS_Store" or name.endswith(".pyc"):
                continue
            path = here / name
            rel = path.relative_to(root).as_posix()
            if rel in skipped:
                continue
            if path.is_symlink() or not stat.S_ISREG(path.lstat().st_mode):
                return None
            files[rel] = path.read_bytes()
    return files, dirs_seen


def tree_sha256(files: dict[str, bytes], dirs_seen: list[str]) -> str:
    digest = hashlib.sha256()
    for d in sorted(dirs_seen):
        digest.update(b"D\0" + d.encode("utf-8") + b"\0")
    for rel in sorted(files):
        data = files[rel]
        digest.update(
            b"F\0" + rel.encode("utf-8") + b"\0" + str(len(data)).encode("ascii") + b"\0" + data
        )
    return digest.hexdigest()


def is_owned_skill_symlink(dest: Path, skill_name: str) -> bool:
    if not dest.is_symlink():
        return False
    suffix = f"/skills/{skill_name}"
    try:
        raw = os.readlink(dest).rstrip("/")
    except OSError:
        return False
    if raw.endswith(suffix):
        return True
    try:
        resolved = str(dest.resolve()).rstrip("/")
    except OSError:
        return False
    return resolved.endswith(suffix)


def is_owned_skill_dir(dest: Path, skill_name: str) -> bool:
    if dest.is_symlink():
        return is_owned_skill_symlink(dest, skill_name)
    if not dest.is_dir():
        return False
    marker = dest / SKILL_VERSION_MARKER
    skill_md = dest / "SKILL.md"
    checksum = dest / SKILL_CHECKSUM
    if not marker.is_file() or marker.is_symlink():
        return False
    if not skill_md.is_file() or skill_md.is_symlink():
        return False
    if checksum.exists() and (checksum.is_symlink() or not checksum.is_file()):
        return False
    if frontmatter_skill_name(skill_md) != skill_name:
        return False
    return collect_skill_tree(dest, ignore_names={SKILL_VERSION_MARKER, SKILL_CHECKSUM}) is not None


def matches_git_release_skill(skill_name: str, version: str, data: bytes) -> bool:
    if not re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+", version) or not (REPO_ROOT / ".git").exists():
        return False

    def git(*args: str) -> bytes:
        return subprocess.check_output(
            ["git", "--no-replace-objects", *args],
            cwd=REPO_ROOT,
            stderr=subprocess.DEVNULL,
            env={
                **{k: v for k, v in os.environ.items() if not k.startswith("GIT_")},
                "GIT_NO_LAZY_FETCH": "1",
            },
        )

    try:
        tags = git("tag", "--list", "v[0-9]*", "--sort=-version:refname").splitlines()
    except (OSError, subprocess.CalledProcessError):
        return False
    for tag in tags:
        if not re.fullmatch(rb"v[0-9]+\.[0-9]+\.[0-9]+", tag):
            continue
        ref = "refs/tags/" + tag.decode("ascii")
        try:
            if git("cat-file", "blob", f"{ref}:VERSION").strip() == version.encode():
                if git("cat-file", "blob", f"{ref}:skills/{skill_name}/SKILL.md") == data:
                    return True
        except (OSError, subprocess.CalledProcessError):
            continue
    return False


def pristine_copy(dest: Path, skill_name: str) -> bool:
    """Only replace or remove a copy whose original content can be established."""
    tree = collect_skill_tree(dest, ignore_names={SKILL_VERSION_MARKER, SKILL_CHECKSUM})
    if tree is None:
        return False
    files, dirs_seen = tree
    if "SKILL.md" not in files:
        return False
    checksum = dest / SKILL_CHECKSUM
    if checksum.exists():
        stored = checksum.read_bytes().strip()
        if stored == tree_sha256(files, dirs_seen).encode("ascii"):
            return True
        if list(files) == ["SKILL.md"] and not dirs_seen:
            return stored == hashlib.sha256(files["SKILL.md"]).hexdigest().encode("ascii")
        return False
    src = skill_source(skill_name)
    if src.is_dir():
        src_tree = collect_skill_tree(src)
        if src_tree is not None and (files, dirs_seen) == src_tree:
            return True
    if list(files) == ["SKILL.md"] and not dirs_seen:
        version = (dest / SKILL_VERSION_MARKER).read_text(encoding="utf-8", errors="replace").strip()
        return matches_git_release_skill(skill_name, version, files["SKILL.md"])
    return False


def is_prunable_legacy_mainline(dest: Path) -> bool:
    """True only when dest is clearly a pristine managed legacy `mainline` installation."""
    if dest.is_symlink():
        return is_owned_skill_symlink(dest, LEGACY_MAINLINE_NAME)
    if not dest.is_dir():
        return False
    marker = dest / SKILL_VERSION_MARKER
    skill_md = dest / "SKILL.md"
    checksum = dest / SKILL_CHECKSUM
    if not marker.is_file() or marker.is_symlink():
        return False
    if not skill_md.is_file() or skill_md.is_symlink():
        return False
    if frontmatter_skill_name(skill_md) != LEGACY_MAINLINE_NAME:
        return False
    allowed = {"SKILL.md", SKILL_VERSION_MARKER, SKILL_CHECKSUM, ".DS_Store"}
    for entry in dest.iterdir():
        if entry.name not in allowed or entry.is_symlink() or not entry.is_file():
            return False
    data = skill_md.read_bytes()
    if checksum.exists():
        stored = checksum.read_bytes().strip()
        raw_digest = hashlib.sha256(data).hexdigest().encode("ascii")
        tree_digest = tree_sha256({"SKILL.md": data}, []).encode("ascii")
        return stored in (raw_digest, tree_digest)
    version = marker.read_text(encoding="utf-8", errors="replace").strip()
    return matches_git_release_skill(LEGACY_MAINLINE_NAME, version, data)


def valid_manifest_relpath(name: object) -> bool:
    if not isinstance(name, str) or not name or name == LONG_RUN_MANIFEST or "\\" in name:
        return False
    path = Path(name)
    return (
        not path.is_absolute()
        and bool(path.parts)
        and all(part not in ("", ".", "..") for part in path.parts)
    )


def is_prunable_legacy_long_run(dest: Path) -> bool:
    """True only when dest is clearly a pristine managed legacy `long-run` installation."""
    if dest.is_symlink():
        return is_owned_skill_symlink(dest, LEGACY_LONG_RUN_NAME)
    if not dest.is_dir():
        return False
    skill_md = dest / "SKILL.md"
    manifest = dest / LONG_RUN_MANIFEST
    if not skill_md.is_file() or skill_md.is_symlink():
        return False
    if frontmatter_skill_name(skill_md) != LEGACY_LONG_RUN_NAME:
        return False
    if not manifest.is_file() or manifest.is_symlink():
        return False
    try:
        prior = json.loads(manifest.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError):
        return False
    if not isinstance(prior, dict) or "SKILL.md" not in prior:
        return False
    if any(
        not valid_manifest_relpath(k) or not isinstance(v, str) or not SHA256_RE.fullmatch(v)
        for k, v in prior.items()
    ):
        return False
    tree = collect_skill_tree(dest, ignore_names={LONG_RUN_MANIFEST})
    if tree is None:
        return False
    files, dirs_seen = tree
    expected_dirs = {
        parent.as_posix()
        for rel in prior
        for parent in Path(rel).parents
        if parent.as_posix() != "."
    }
    if set(files) != set(prior) or not set(dirs_seen).issubset(expected_dirs):
        return False
    return all(hashlib.sha256(data).hexdigest() == prior[rel] for rel, data in files.items())


def is_prunable_legacy(dest: Path, legacy_name: str) -> bool:
    if legacy_name == LEGACY_MAINLINE_NAME:
        return is_prunable_legacy_mainline(dest)
    if legacy_name == LEGACY_LONG_RUN_NAME:
        return is_prunable_legacy_long_run(dest)
    return False


def check_managed_skill(dest: Path, skill_name: str) -> None:
    if not is_owned_skill_dir(dest, skill_name):
        raise InstallError(f"unrecognized skill entry at {dest}")
    if not dest.is_symlink() and not pristine_copy(dest, skill_name):
        raise InstallError(
            f"preserving local changes or unverified copy at {dest}. Back it up before replacing it."
        )


def preflight_paths(hosts: list[HostSpec]) -> None:
    """No two entries may alias or contain each other, even across hosts."""
    paths = [skill_source(name) for name in SKILL_NAMES]
    for spec in hosts:
        for name in SKILL_NAMES:
            paths.append(spec.skill_root / name)
        if spec.policy_path is not None:
            paths.append(spec.policy_path)

    def entry(path: Path) -> Path:
        # Keep the leaf of a managed link. On macOS even missing names can
        # collide by case after creation, so compare them conservatively.
        target = path.parent.resolve() / path.name
        return Path(str(target).casefold()) if sys.platform == "darwin" else target

    targets = [entry(path) for path in paths]
    # A parent alias can traverse an installed link that refresh will retarget.
    roots = set(targets)
    roots.update(entry(path.resolve()) for path in paths if path.is_symlink())
    for path, target in zip(paths, targets):
        parents = set(target.parents)
        parents.update(entry(parent) for parent in path.absolute().parents)
        if targets.count(target) > 1 or not roots.isdisjoint(parents):
            raise InstallError(f"installation overlaps the source or another target: {path}")


def preflight_skill_dest(dest: Path, skill_name: str, force: bool) -> None:
    check_writable_dir(dest.parent, f"skill root {dest.parent}")
    if not dest.exists() and not dest.is_symlink():
        return
    if force:
        check_removable_tree(dest)
        return
    check_managed_skill(dest, skill_name)
    check_removable_tree(dest)


def stage_skill(dest: Path, skill_name: str, mode: str, version: str) -> None:
    src = skill_source(skill_name)
    if mode == "link":
        dest.symlink_to(src)
    else:
        shutil.copytree(
            src,
            dest,
            ignore=shutil.ignore_patterns("__pycache__", "*.pyc", ".DS_Store"),
        )
        (dest / SKILL_VERSION_MARKER).write_text(version + "\n", encoding="utf-8")
        tree = collect_skill_tree(dest, ignore_names={SKILL_VERSION_MARKER, SKILL_CHECKSUM})
        if tree is None:
            raise InstallError(f"failed to hash staged skill at {dest}")
        digest = tree_sha256(*tree)
        (dest / SKILL_CHECKSUM).write_text(digest + "\n", encoding="ascii")


def host_is_installed(spec: HostSpec) -> bool:
    for name in (*SKILL_NAMES, LEGACY_MAINLINE_NAME):
        dest = spec.skill_root / name
        if dest.exists() or dest.is_symlink():
            return True
    if spec.policy_path is not None and spec.policy_path.is_file() and not spec.policy_path.is_symlink():
        try:
            text = spec.policy_path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            return False
        return POLICY_START in text or POLICY_END in text
    return False


def infer_host_install_mode(spec: HostSpec, dest: Path) -> str:
    if dest.is_symlink():
        return "link"
    if dest.exists():
        return "copy"
    for name in (*SKILL_NAMES, LEGACY_MAINLINE_NAME):
        probe = spec.skill_root / name
        if probe.is_symlink():
            return "link"
    return "copy"


def policy_temp(path: Path) -> Path:
    return path.with_name(f".{path.name}.mainline-tmp")


def plan_policy(spec: HostSpec, block: str) -> tuple[bytes | None, bytes] | None:
    path = spec.policy_path
    if path is None or (not block and not path.exists() and not path.is_symlink()):
        return None
    check_writable_target(path, f"{spec.name} global policy")
    before = path.read_bytes() if path.exists() else None
    text = (before or b"").decode("utf-8")
    after = edit_policy_block(text, block, str(path)).encode("utf-8")
    if after == before:
        return None
    tmp = policy_temp(path)
    if after and (tmp.exists() or tmp.is_symlink()):
        raise InstallError(f"temporary file already exists: {tmp}")
    return before, after


def replace_policy(
    path: Path, before: bytes | None, after: bytes, backup: Path, undo: ExitStack
) -> None:
    if path.is_symlink() or (path.read_bytes() if path.exists() else None) != before:
        raise InstallError(f"policy changed since preflight: {path}")
    if before is not None:
        shutil.copy2(path, backup)
    if after:
        tmp = policy_temp(path)
        stream = tmp.open("xb")
        try:
            with stream:
                if before is not None:
                    tmp.chmod(stat.S_IMODE(backup.stat().st_mode))
                stream.write(after)
            os.replace(tmp, path)
        except BaseException:
            tmp.unlink(missing_ok=True)
            raise
    else:
        path.unlink()
    if before is None:
        undo.callback(path.unlink)
    else:
        undo.callback(backup.replace, path)
    if after and path.read_bytes() != after:
        raise InstallError(f"policy verification failed at {path}")


def change_hosts(
    hosts: list[HostSpec],
    *,
    uninstall: bool = False,
    mode: str | None = None,
    force: bool = False,
) -> None:
    """Preflight every target, then retain originals until the entire request succeeds."""
    block = "" if uninstall else canonical_policy_block()
    version = "" if uninstall else repo_version()
    if not uninstall:
        for name in SKILL_NAMES:
            src = skill_source(name)
            if not (src / "SKILL.md").is_file():
                raise InstallError(f"missing skill source: {src}")
    preflight_paths(hosts)

    plans = []
    for spec in hosts:
        skill_plans: list[tuple[str, Path, str]] = []
        for name in SKILL_NAMES:
            dest = spec.skill_root / name
            if not uninstall or dest.exists() or dest.is_symlink():
                preflight_skill_dest(dest, name, force)
            install_mode = mode or infer_host_install_mode(spec, dest)
            skill_plans.append((name, dest, install_mode))

        legacy_prune: list[tuple[str, Path]] = []
        legacy_keep: list[tuple[str, Path]] = []
        legacy_candidates = (LEGACY_MAINLINE_NAME,) if uninstall else LEGACY_PRUNE_NAMES
        for legacy_name in legacy_candidates:
            legacy = spec.skill_root / legacy_name
            if not legacy.exists() and not legacy.is_symlink():
                continue
            if is_prunable_legacy(legacy, legacy_name):
                check_writable_dir(legacy.parent, f"skill root {legacy.parent}")
                check_removable_tree(legacy)
                legacy_prune.append((legacy_name, legacy))
            else:
                legacy_keep.append((legacy_name, legacy))

        plans.append((spec, skill_plans, legacy_prune, legacy_keep, plan_policy(spec, block)))

    messages: list[str] = []
    parents, scratch, undo = ExitStack(), ExitStack(), ExitStack()

    def workdir(parent: Path) -> Path:
        for directory in (*reversed(parent.parents), parent):
            if not directory.exists():
                directory.mkdir()
                parents.callback(directory.rmdir)
        area = Path(tempfile.mkdtemp(prefix=".mainline-", dir=parent))
        scratch.callback(shutil.rmtree, area)
        return area

    try:
        for spec, skill_plans, legacy_prune, legacy_keep, policy in plans:
            any_skill_changed = False
            for name, dest, install_mode in skill_plans:
                exists = dest.exists() or dest.is_symlink()
                if exists or not uninstall:
                    any_skill_changed = True
                    area = workdir(dest.parent)
                    staged, old = area / "new", area / "old"
                    if not uninstall:
                        stage_skill(staged, name, install_mode, version)
                    if exists:
                        dest.rename(old)
                        undo.callback(old.rename, dest)
                    if not uninstall:
                        staged.rename(dest)
                        undo.callback(dest.rename, staged)
                        messages.append(f"{spec.name}: installed {name} at {dest} ({install_mode})")
                    else:
                        messages.append(f"{spec.name}: removed {name} at {dest}")

            for legacy_name, legacy in legacy_prune:
                any_skill_changed = True
                area = workdir(legacy.parent)
                old = area / f"legacy-{legacy_name}"
                legacy.rename(old)
                undo.callback(old.rename, legacy)
                verb = "removed" if uninstall else "pruned"
                messages.append(f"{spec.name}: {verb} legacy {legacy_name} at {legacy}")

            for legacy_name, legacy in legacy_keep:
                messages.append(
                    f"{spec.name}: kept non-managed or modified legacy {legacy_name} at {legacy}"
                )

            path = spec.policy_path
            if policy is not None and path is not None:
                replace_policy(path, *policy, workdir(path.parent) / "old", undo)
                messages.append(f"{spec.name}: updated global policy in {path}")
            elif path is None and not uninstall:
                messages.append(
                    "cursor: update Cursor User Rules manually via `./install.sh policy --clipboard`"
                )
            elif not any_skill_changed and uninstall:
                messages.append(f"{spec.name}: nothing installed")
    except BaseException:
        # If restoring an original fails, leave its private backup for recovery.
        try:
            undo.close()
        except OSError as exc:
            raise InstallError(f"rollback failed, kept .mainline-* backups: {exc}") from exc
        scratch.close()
        parents.close()
        raise

    try:
        scratch.close()
    except OSError as exc:
        print(
            f"Warning: changes applied, could not clean up temporary files: {exc}",
            file=sys.stderr,
        )
    for message in messages:
        print(message)


# ---- Policy output / clipboard ---------------------------------------------


def run_policy(to_clipboard: bool) -> int:
    block = canonical_policy_block()
    if not to_clipboard:
        sys.stdout.write(block)
        return 0

    clipboard_commands = (
        ["pbcopy"],
        ["wl-copy"],
        ["xclip", "-selection", "clipboard"],
        ["xsel", "--clipboard", "--input"],
        ["clip.exe"],
    )
    copied = False
    for cmd in clipboard_commands:
        if shutil.which(cmd[0]):
            done = subprocess.run(cmd, input=block, text=True, check=False)
            if done.returncode == 0:
                copied = True
                break
    if copied:
        print("Copied the global policy block to clipboard.")
    else:
        print("No clipboard utility found; printing canonical policy block:", file=sys.stderr)
        sys.stdout.write(block)
    print("Paste into Cursor Settings -> Rules -> User Rules (replacing any previous block).")
    return 0


# ---- Doctor diagnostics ----------------------------------------------------


def finding(severity: str, check: str, message: str, **extra: object) -> dict:
    item = {"severity": severity, "check": check, "message": message}
    item.update(extra)
    return item


def sort_findings(items: list[dict]) -> list[dict]:
    return sorted(items, key=lambda x: (SEVERITY_ORDER[x["severity"]], x["check"], x["message"]))


def check_installed_skill(dest: Path, skill_name: str, version: str, host: str) -> dict:
    if not dest.exists() and not dest.is_symlink():
        return finding(
            "error",
            "skill-missing",
            f"{host}: {skill_name} is missing at {dest}",
            host=host,
            skill=skill_name,
            path=str(dest),
        )
    if not is_owned_skill_dir(dest, skill_name):
        return finding(
            "error",
            "skill-unrecognized",
            f"{host}: {dest} was not installed by Mainline Skill",
            host=host,
            skill=skill_name,
            path=str(dest),
        )
    expected_tree = collect_skill_tree(skill_source(skill_name))
    actual_tree = collect_skill_tree(
        dest.resolve() if dest.is_symlink() else dest,
        ignore_names={SKILL_VERSION_MARKER, SKILL_CHECKSUM},
    )
    if (
        expected_tree is None
        or actual_tree is None
        or expected_tree != actual_tree
        or (not dest.is_symlink() and not pristine_copy(dest, skill_name))
    ):
        return finding(
            "error",
            "skill-drift",
            f"{host}: installed {skill_name} at {dest} differs from checkout",
            host=host,
            skill=skill_name,
            path=str(dest),
        )
    if not dest.is_symlink():
        installed_ver = (dest / SKILL_VERSION_MARKER).read_text(encoding="utf-8").strip()
        if installed_ver != version:
            return finding(
                "error",
                "version-drift",
                f"{host}: {skill_name} at {dest} is {installed_ver or 'unknown'}, checkout is {version}",
                host=host,
                skill=skill_name,
                path=str(dest),
            )
    mode = "link" if dest.is_symlink() else "copy"
    return finding(
        "info",
        "skill-ok",
        f"{host}: {skill_name} current ({version}, {mode})",
        host=host,
        skill=skill_name,
        path=str(dest),
    )


def check_global_hosts(version: str, expected_block: str) -> list[dict]:
    results: list[dict] = []
    for name in HOST_ORDER:
        spec = host_specs()[name]
        skill_dests = [(skill_name, spec.skill_root / skill_name) for skill_name in SKILL_NAMES]
        any_skill = any(d.exists() or d.is_symlink() for _, d in skill_dests)
        legacy_mainline = spec.skill_root / LEGACY_MAINLINE_NAME
        has_legacy_mainline = legacy_mainline.exists() or legacy_mainline.is_symlink()

        if spec.policy_path is None:
            if not any_skill and not has_legacy_mainline:
                results.append(
                    finding("info", "host-disabled", f"{name}: not installed", host=name)
                )
            else:
                for skill_name, dest in skill_dests:
                    results.append(check_installed_skill(dest, skill_name, version, name))
                results.append(
                    finding(
                        "info",
                        "cursor-manual-policy",
                        "cursor: verify User Rules manually (`./install.sh policy --clipboard`)",
                        host="cursor",
                    )
                )
                for legacy_name in LEGACY_PRUNE_NAMES:
                    legacy = spec.skill_root / legacy_name
                    if legacy.exists() or legacy.is_symlink():
                        results.append(
                            finding(
                                "warn",
                                "legacy-skill-present",
                                f"{name}: legacy {legacy_name} still present at {legacy}; migrate with ./install.sh refresh or remove manually if customized",
                                host=name,
                                path=str(legacy),
                            )
                        )
            continue

        p_status = inspect_policy_status(spec.policy_path, expected_block)
        if not any_skill and not has_legacy_mainline and p_status == "missing":
            results.append(
                finding("info", "host-disabled", f"{name}: not installed", host=name)
            )
            continue

        for skill_name, dest in skill_dests:
            results.append(check_installed_skill(dest, skill_name, version, name))
        if p_status == "current":
            results.append(
                finding(
                    "info",
                    "policy-ok",
                    f"{name}: global policy current in {spec.policy_path}",
                    host=name,
                    path=str(spec.policy_path),
                )
            )
        elif p_status == "missing":
            results.append(
                finding(
                    "error",
                    "policy-missing",
                    f"{name}: Skill is installed without global policy in {spec.policy_path}",
                    host=name,
                    path=str(spec.policy_path),
                )
            )
        elif p_status == "malformed":
            results.append(
                finding(
                    "error",
                    "policy-malformed",
                    f"{name}: malformed policy markers in {spec.policy_path}",
                    host=name,
                    path=str(spec.policy_path),
                )
            )
        else:
            results.append(
                finding(
                    "error",
                    "policy-drift",
                    f"{name}: global policy differs from checkout in {spec.policy_path}",
                    host=name,
                    path=str(spec.policy_path),
                )
            )
        for legacy_name in LEGACY_PRUNE_NAMES:
            legacy = spec.skill_root / legacy_name
            if legacy.exists() or legacy.is_symlink():
                results.append(
                    finding(
                        "warn",
                        "legacy-skill-present",
                        f"{name}: legacy {legacy_name} still present at {legacy}; migrate with ./install.sh refresh or remove manually if customized",
                        host=name,
                        path=str(legacy),
                    )
                )
    return sort_findings(results)


def markdown_lines(text: str) -> list[str]:
    """Keep prose outside leading YAML and fenced examples."""
    text = re.sub(r"\A---[ \t]*\n.*?^---[ \t]*$", "", text, count=1, flags=re.M | re.S)
    lines = []
    fence: str | None = None
    for line in text.splitlines():
        mark = re.match(r"^\s*(`{3,}|~{3,})", line)
        if mark:
            token = mark.group(1)
            if fence is None:
                fence = token
            elif token.startswith(fence) and not line[mark.end() :].strip():
                fence = None
            continue
        if not fence:
            lines.append(line)
    return lines


def extract_local_md_links(lines: list[str]) -> list[str]:
    refs: list[str] = []
    for line in lines:
        cleaned = re.sub(r"(`+).*?\1", "", line)
        for match in MARKDOWN_LINK_RE.finditer(cleaned):
            raw = match.group(2) or match.group(3)
            parsed = urlsplit(raw)
            if parsed.scheme or parsed.netloc or not parsed.path:
                continue
            rel = unquote(parsed.path)
            if Path(rel).suffix.lower() == ".md" and rel not in refs:
                refs.append(rel)
    return refs


def link_targets_ephemeral_area(project: Path, resolved_target: Path) -> bool:
    try:
        rel = resolved_target.relative_to(project.resolve())
    except ValueError:
        return True
    return any(part in EPHEMERAL_LINK_SEGMENTS for part in rel.parts[:-1])


def mainline_metrics(lines: list[str]) -> tuple[int, int]:
    visible = tables = 0
    header_width = 0
    for line in lines:
        label_only = MARKDOWN_LINK_RE.sub(r"\1", line)
        cells = label_only.strip().strip("|").split("|") if "|" in label_only else []
        if cells and all(re.fullmatch(r"\s*:?-+:?\s*", cell) for cell in cells):
            if len(cells) == header_width:
                tables += 1
            header_width = 0
            continue
        header_width = len(cells)
        visible += len(re.sub(r"[\s#|*>-]", "", label_only))
    return visible, tables


def check_project(project: Path) -> list[dict]:
    docs_root = project / "docs" / "project"
    if not docs_root.is_dir():
        return []
    mainline = docs_root / "MAINLINE.md"
    entries = [p for p in (mainline, docs_root / "README.md") if p.is_file()]
    if not entries and any(p.is_file() for p in docs_root.rglob("*.md")):
        return [
            finding(
                "error",
                "entry-missing",
                f"{docs_root} contains documents without MAINLINE.md or README.md",
                path=str(docs_root),
            )
        ]

    findings: list[dict] = []
    for entry in entries:
        try:
            text = entry.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            findings.append(
                finding("error", "entry-unreadable", f"cannot read {entry}", path=str(entry))
            )
            continue

        lines = markdown_lines(text)
        for ref in extract_local_md_links(lines):
            target = (entry.parent / ref).resolve()
            if target.is_file():
                continue
            if link_targets_ephemeral_area(project, target):
                severity, check, kind = "warn", "missing-artifact-link", "runtime/external path"
            else:
                severity, check, kind = "error", "dead-link", "document"
            findings.append(
                finding(severity, check, f"{entry} links to missing {kind} {ref}", path=str(entry))
            )

        if entry != mainline:
            continue
        count = len(text.splitlines())
        visible, tables = mainline_metrics(lines)
        if count > 55 or visible > 2000:
            findings.append(
                finding(
                    "warn",
                    "mainline-too-long",
                    f"{entry} has {count}/55 lines and {visible}/2000 visible characters",
                    path=str(entry),
                )
            )
        if tables < 2:
            findings.append(
                finding(
                    "warn",
                    "mainline-missing-tables",
                    f"{entry} needs contribution and claim tables (found {tables})",
                    path=str(entry),
                )
            )
    return sort_findings(findings)


def render_doctor(report: dict) -> str:
    lines = [f"Mainline Skill doctor — {report['checkout']} ({report['version']})", "", "GLOBAL"]
    for item in report["global"]:
        lines.append(f"  {item['severity']:<5}  {item['check']:<22}  {item['message']}")
    lines.append("")
    counts = report["summary"]
    lines.append(
        f"PROJECTS ({counts['projects']} checked, {counts['projects_with_errors']} with errors)"
    )
    for proj in report["projects"]:
        if not proj["findings"]:
            continue
        lines.append("")
        lines.append(f"  {proj['path']}")
        for item in proj["findings"]:
            lines.append(f"    {item['severity']:<5}  {item['check']:<22}  {item['message']}")
    clean = [p["path"] for p in report["projects"] if not p["findings"]]
    if clean:
        lines.append("")
        lines.append("  clean: " + ", ".join(clean))
    lines.append("")
    lines.append(
        f"  totals: {counts['error']} error, {counts['warn']} warn, {counts['info']} info"
    )
    return "\n".join(lines)


def run_doctor(project_arg: str | None, as_json: bool) -> int:
    version = repo_version()
    expected_block = canonical_policy_block()

    if project_arg is not None:
        project_path = Path(os.path.abspath(os.path.expanduser(project_arg)))
        if not project_path.is_dir():
            raise UsageError(f"not a directory: {project_path}")
        projects = [project_path.resolve()]
    else:
        cwd = Path.cwd().resolve()
        projects = [cwd] if (cwd / "docs" / "project").is_dir() else []

    global_findings = check_global_hosts(version, expected_block)
    project_reports = [
        {"path": str(proj), "findings": check_project(proj)} for proj in projects
    ]
    project_reports.sort(
        key=lambda item: (
            min((SEVERITY_ORDER[f["severity"]] for f in item["findings"]), default=3),
            item["path"],
        )
    )
    all_findings = global_findings + [
        f for proj in project_reports for f in proj["findings"]
    ]
    report = {
        "version": version,
        "checkout": str(REPO_ROOT),
        "global": global_findings,
        "projects": project_reports,
        "summary": {
            "projects": len(project_reports),
            "projects_with_errors": sum(
                1
                for proj in project_reports
                if any(f["severity"] == "error" for f in proj["findings"])
            ),
            "error": sum(1 for f in all_findings if f["severity"] == "error"),
            "warn": sum(1 for f in all_findings if f["severity"] == "warn"),
            "info": sum(1 for f in all_findings if f["severity"] == "info"),
        },
    }
    if as_json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        print(render_doctor(report))
    return 1 if report["summary"]["error"] else 0


# ---- CLI argument parsing & dispatch ---------------------------------------


def resolve_host_targets(tokens: list[str]) -> list[str]:
    if not tokens:
        raise UsageError("specify at least one host (agy, codex, claude, cursor, opencode) or all")
    if "all" in tokens:
        if len(tokens) > 1:
            raise UsageError("`all` cannot be combined with individual host names")
        return list(HOST_ORDER)
    selected: list[str] = []
    for token in tokens:
        canonical = HOST_ALIASES.get(token)
        if canonical is None:
            raise UsageError(f"unknown target: {token}")
        if canonical not in selected:
            selected.append(canonical)
    return selected


def parse_and_run(argv: list[str]) -> int:
    if not argv:
        raise UsageError("missing command or host target")
    if argv in (["-h"], ["--help"]):
        sys.stdout.write(USAGE_TEXT)
        return 0

    head = argv[0]
    if head == "doctor":
        as_json = False
        project_arg: str | None = None
        i = 1
        while i < len(argv):
            arg = argv[i]
            if arg == "--json":
                as_json = True
                i += 1
            elif arg == "--project":
                if i + 1 >= len(argv):
                    raise UsageError("--project requires a directory path")
                project_arg = argv[i + 1]
                i += 2
            elif arg in ("-h", "--help"):
                sys.stdout.write(USAGE_TEXT)
                return 0
            else:
                raise UsageError(f"unknown doctor option: {arg}")
        return run_doctor(project_arg=project_arg, as_json=as_json)

    if head == "policy":
        to_clipboard = False
        for arg in argv[1:]:
            if arg == "--clipboard":
                to_clipboard = True
            elif arg in ("-h", "--help"):
                sys.stdout.write(USAGE_TEXT)
                return 0
            else:
                raise UsageError(f"unknown policy option: {arg}")
        return run_policy(to_clipboard=to_clipboard)

    if head == "uninstall":
        rest = argv[1:]
        if rest in (["-h"], ["--help"]):
            sys.stdout.write(USAGE_TEXT)
            return 0
        targets = resolve_host_targets(rest)
        specs = host_specs()
        change_hosts([specs[name] for name in targets], uninstall=True)
        return 0

    explicit_mode: str | None = None
    force = False
    tokens: list[str] = []
    for arg in argv:
        if arg == "--copy":
            if explicit_mode == "link":
                raise UsageError("cannot combine --copy and --link")
            explicit_mode = "copy"
        elif arg == "--link":
            if explicit_mode == "copy":
                raise UsageError("cannot combine --copy and --link")
            explicit_mode = "link"
        elif arg == "--force":
            force = True
        elif arg in ("-h", "--help"):
            sys.stdout.write(USAGE_TEXT)
            return 0
        elif arg.startswith("-"):
            raise UsageError(f"unknown option: {arg}")
        else:
            tokens.append(arg)

    if not tokens:
        raise UsageError("specify a host target (agy, codex, claude, cursor, opencode), all, or refresh")

    specs = host_specs()
    if tokens == ["refresh"]:
        installed = [name for name in HOST_ORDER if host_is_installed(specs[name])]
        if not installed:
            raise InstallError(
                "no installed hosts found; run `./install.sh <host>` first"
            )
        change_hosts([specs[name] for name in installed], mode=explicit_mode, force=force)
        return 0

    if "refresh" in tokens:
        raise UsageError("`refresh` cannot be combined with other targets")
    if any(t in ("doctor", "policy", "uninstall") for t in tokens):
        raise UsageError("subcommands (doctor, policy, uninstall) must appear first")

    targets = resolve_host_targets(tokens)
    mode = explicit_mode or os.environ.get("MAINLINE_INSTALL_MODE", "copy")
    if mode not in ("copy", "link"):
        raise UsageError(f"invalid MAINLINE_INSTALL_MODE: {mode}")

    change_hosts([specs[name] for name in targets], mode=mode, force=force)
    return 0


def main() -> int:
    try:
        return parse_and_run(sys.argv[1:])
    except UsageError as exc:
        print(f"Error: {exc}\n", file=sys.stderr)
        sys.stderr.write(USAGE_TEXT)
        return 2
    except (InstallError, OSError, UnicodeError) as exc:
        print(f"Mainline Skill error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())

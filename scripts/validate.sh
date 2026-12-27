#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

if [[ $# -gt 0 ]]; then
  echo "Usage: ./scripts/validate.sh" >&2
  exit 2
fi

bash -n "$ROOT/install.sh" "$ROOT/scripts/validate.sh"

PYTHONDONTWRITEBYTECODE=1 python3 - "$ROOT" <<'PY'
import pathlib
import re
import sys

root = pathlib.Path(sys.argv[1])
version = (root / "VERSION").read_text(encoding="utf-8").strip()
if not re.fullmatch(r"\d+\.\d+\.\d+", version):
    raise SystemExit(f"VERSION must be semver, got: {version!r}")

for name in ("CHANGELOG.md", "CHANGELOG_ZH.md"):
    newest = re.search(r"^## \[v(\d+\.\d+\.\d+)\]", (root / name).read_text(encoding="utf-8"), re.M)
    if not newest or newest.group(1) != version:
        raise SystemExit(f"{name}: newest entry must be v{version}")

for doc in sorted(root.glob("*.md")):
    for target in re.findall(r"\]\(([^)\s]+)\)", doc.read_text(encoding="utf-8")):
        if "://" not in target and not target.startswith("#") and not (root / target.split("#")[0]).exists():
            raise SystemExit(f"{doc.name}: broken link {target}")

skills_root = root / "skills"
skill_dirs = sorted(p.name for p in skills_root.iterdir() if p.is_dir() and not p.name.startswith("."))
if skill_dirs != ["mainline-discuss", "mainline-run"]:
    raise SystemExit(f"skills/ must contain only mainline-discuss and mainline-run, got: {skill_dirs}")

expected_layouts = {
    "mainline-discuss": ["SKILL.md"],
    "mainline-run": [
        "SKILL.md",
        "references/hosts.md",
        "references/peer-cli.md",
        "scripts/check_goal.py",
    ],
}

def check_frontmatter(skill_md: pathlib.Path, expected_name: str) -> None:
    text = skill_md.read_text(encoding="utf-8")
    match = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    if not match:
        raise SystemExit(f"{skill_md}: missing YAML frontmatter")
    fields = {}
    for line in match.group(1).splitlines():
        if ":" not in line:
            raise SystemExit(f"{skill_md}: invalid frontmatter line: {line!r}")
        key, value = line.split(":", 1)
        fields[key.strip()] = value.strip()
    if set(fields) != {"name", "description"}:
        raise SystemExit(f"{skill_md}: frontmatter must have only name and description, got: {sorted(fields)}")
    if fields["name"] != expected_name:
        raise SystemExit(f"{skill_md}: unexpected skill name: {fields['name']!r}")
    if not fields["description"].startswith("Use when "):
        raise SystemExit(f"{skill_md}: description must start with 'Use when '")

for skill_name, expected_files in expected_layouts.items():
    skill_dir = skills_root / skill_name
    actual_files = sorted(
        p.relative_to(skill_dir).as_posix()
        for p in skill_dir.rglob("*")
        if p.is_file() and p.name != ".DS_Store" and "__pycache__" not in p.parts
    )
    if actual_files != expected_files:
        raise SystemExit(f"{skill_name} must contain {expected_files}, got: {actual_files}")
    check_frontmatter(skill_dir / "SKILL.md", skill_name)
    for rel in actual_files:
        if not rel.endswith(".md"):
            continue
        md_file = skill_dir / rel
        for target in re.findall(r"\]\(([^)\s]+)\)", md_file.read_text(encoding="utf-8")):
            if "://" not in target and not target.startswith("#"):
                resolved = (md_file.parent / target.split("#")[0]).resolve()
                if not resolved.exists():
                    raise SystemExit(f"{md_file.relative_to(root)}: broken relative link {target}")

word_limits = {
    "policy/global.md": 220,
    "skills/mainline-discuss/SKILL.md": 450,
    "skills/mainline-run/SKILL.md": 600,
    "skills/mainline-run/references/hosts.md": 700,
    "skills/mainline-run/references/peer-cli.md": 600,
}
for rel, cap in word_limits.items():
    words = len((root / rel).read_text(encoding="utf-8").split())
    if words > cap:
        raise SystemExit(f"{rel}: {words} words exceeds limit {cap}")

forbidden_patterns = [
    re.compile(r"/Users/"),
    re.compile(r"/home/"),
    re.compile(r"\b(?:WorldModel|ServerPilot|RoboDojo|code2video|code2blender|mt-code-agent|VeloxSeg|WRBench)\b"),
]
scan_files = [
    root / "policy" / "global.md",
    root / "docs" / "project" / "MAINLINE.md",
    *sorted(root.glob("*.md")),
    *sorted(p for p in (root / "skills").rglob("*") if p.is_file() and "__pycache__" not in p.parts and p.name != ".DS_Store"),
    *sorted(p for p in (root / "scripts").rglob("*") if p.is_file() and "__pycache__" not in p.parts and p.name != ".DS_Store" and p.name != "validate.sh"),
]
for path in scan_files:
    if not path.is_file():
        continue
    text = path.read_text(encoding="utf-8")
    for pat in forbidden_patterns:
        if pat.search(text):
            raise SystemExit(f"{path.relative_to(root)}: forbidden private token matched {pat.pattern!r}")
PY

PYTHONDONTWRITEBYTECODE=1 python3 -m unittest scripts.tests.test_mainline_behavior scripts.tests.test_check_goal

echo "OK: Mainline Skill validation"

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

skill_dir = root / "skills" / "mainline"
files = sorted(p.relative_to(skill_dir).as_posix() for p in skill_dir.rglob("*") if p.is_file())
if files != ["SKILL.md"]:
    raise SystemExit(f"mainline must contain only SKILL.md, got: {files}")

text = (skill_dir / "SKILL.md").read_text(encoding="utf-8")
match = re.match(r"^---\n(.*?)\n---\n", text, re.S)
if not match:
    raise SystemExit("SKILL.md is missing YAML frontmatter")
fields = {}
for line in match.group(1).splitlines():
    if ":" not in line:
        raise SystemExit(f"invalid frontmatter line: {line!r}")
    key, value = line.split(":", 1)
    fields[key.strip()] = value.strip()
if set(fields) != {"name", "description"}:
    raise SystemExit(f"SKILL.md frontmatter must have only name and description, got: {sorted(fields)}")
if fields["name"] != "mainline":
    raise SystemExit(f"unexpected skill name: {fields['name']!r}")
if not fields["description"].startswith("Use when "):
    raise SystemExit("SKILL.md description must start with 'Use when '")
PY

PYTHONDONTWRITEBYTECODE=1 python3 -m unittest scripts.tests.test_mainline_behavior

echo "OK: Mainline Skill validation"

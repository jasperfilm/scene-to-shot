"""Produce two deterministic ZIPs from an explicit, reviewed inventory."""

import argparse
import hashlib
import re
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SLUG = "scene-to-shot"
RELEASE = "1.0.0-rc.2"
GUIDES = (
    "acting criticism direction documentary edit image library production scene story"
)
SHEETS = "budget camera character compare day diagnosis documentary edit history note project rehearsal series shots structure theory"
SKILL = [
    "LICENSE",
    "SKILL.md",
    "agents/openai.yaml",
    "examples/receipt.md",
    "examples/ferry.md",
    "examples/lab.md",
    "examples/series.md",
    "examples/catalog.csv",
    "examples/plan.json",
    "scripts/locate.py",
    "scripts/plan.py",
    "scripts/workbook.py",
    *[f"references/{base}.md" for base in GUIDES.split()],
    *[f"templates/{base}.md" for base in SHEETS.split()],
]
EXTRA = [
    "LICENSE",
    ".gitignore",
    "README.md",
    "README.en.md",
    "CONTRIBUTING.md",
    "CHANGELOG.md",
    "docs/install.md",
    "docs/before-after.md",
    ".github/ISSUE_TEMPLATE/feedback.md",
    ".github/PULL_REQUEST_TEMPLATE.md",
    ".gitattributes",
    "tools/demo.py",
    "tests/test_release.py",
    "tools/package.py",
    "tests/test_tools.py",
]


def read_files():
    wanted = set(EXTRA + [SLUG + "/" + name for name in SKILL])
    found = {}
    for name in sorted(wanted):
        src = ROOT / name
        if src.is_symlink() or any((ROOT / p).is_symlink() for p in Path(name).parents):
            raise ValueError("symbolic link: " + name)
        raw = src.read_bytes()
        data = raw.decode("utf-8")
        if not data.strip() or len(raw) > 128 * 1024 or b"\x00" in raw:
            raise ValueError("unexpected resource: " + name)
        if re.search(
            r"/(?:Users|Volumes)/|[A-Za-z]:\\Users\\|https?[:]/[/]|@gmail[.]com", data
        ):
            raise ValueError("review local path or external reference: " + name)
        if name.endswith(".md"):
            for link in re.findall(r"\]\(([^)]+)\)", data):
                target = (src.parent / link).resolve().relative_to(ROOT).as_posix()
                if target not in wanted and not any(
                    x.startswith(target + "/") for x in wanted
                ):
                    raise ValueError(f"{name} -> {link}")
                if name.startswith(SLUG + "/") and not target.startswith(SLUG + "/"):
                    raise ValueError("standalone link outside skill")
        found[name] = raw
    for name in ("README.md", "README.en.md", "CHANGELOG.md", "docs/install.md"):
        if RELEASE.encode() not in found[name]:
            raise ValueError("release version missing: " + name)
    if found["LICENSE"] != found[SLUG + "/LICENSE"]:
        raise ValueError("license mismatch")
    return found


def build(out):
    out = out.resolve()
    if out.is_relative_to(ROOT):
        raise ValueError("output must be outside the source tree")
    files = read_files()
    out.mkdir(parents=True, exist_ok=False)
    checks = []
    for full in (False, True):
        base = SLUG + ("-kit" if full else "")
        dest = out / f"{base}-{RELEASE}.zip"
        with zipfile.ZipFile(dest, "x") as z:
            for name, raw in files.items():
                if not full and not name.startswith(SLUG + "/"):
                    continue
                member = zipfile.ZipInfo(
                    (base + "/" if full else "") + name, (2026, 1, 1, 0, 0, 0)
                )
                member.create_system = 3
                member.external_attr = 0o100644 << 16
                z.writestr(
                    member, raw, compress_type=zipfile.ZIP_DEFLATED, compresslevel=9
                )
        with zipfile.ZipFile(dest) as archive:
            if archive.testzip() or len(archive.namelist()) != (
                len(files) if full else len(SKILL)
            ):
                raise ValueError("invalid archive")
        checks.append(hashlib.sha256(dest.read_bytes()).hexdigest() + "  " + dest.name)
    (out / "SHA256SUMS").write_text("\n".join(checks) + "\n", encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    build(parser.parse_args().out)

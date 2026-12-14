"""Try the sample locally, or install only the reviewed skill into one Codex project."""

import argparse
import json
import os
import runpy
import subprocess
import sys
import tempfile
from pathlib import Path

PACKAGE = runpy.run_path(str(Path(__file__).with_name("package.py")))
SLUG = PACKAGE["SLUG"]


def install(project):
    project = project.expanduser().resolve(strict=True)
    if not project.is_dir():
        raise ValueError("Expected an existing project directory")
    if project.is_relative_to(PACKAGE["ROOT"]):
        raise ValueError("Choose a project outside this kit")
    data = PACKAGE["read_files"]()
    base = project
    for part in (".agents", "skills"):
        base = base / part
        if base.is_symlink():
            raise ValueError("Refusing a linked skill directory")
        base.mkdir(exist_ok=True)
    target = base / SLUG
    # Reserve an unused name. Publish the entry point last.
    target.mkdir(exist_ok=False)
    for name in sorted(PACKAGE["SKILL"], key=lambda n: n == "SKILL.md"):
        path = target / name
        path.parent.mkdir(exist_ok=True, parents=True)
        with path.open("xb") as out:
            out.write(data[SLUG + "/" + name])
    return target


def demo(skill, temp):
    src = skill / "examples/plan.json"
    plan = json.loads(src.read_text(encoding="utf-8"))

    def run(path, code):
        proc = subprocess.run(
            [sys.executable, "-B", str(skill / "scripts/plan.py"), str(path), "--json"],
            check=False,
            cwd=temp,
            capture_output=True,
            encoding="utf-8",
            env=dict(os.environ, PYTHONIOENCODING="utf-8"),
        )
        if proc.returncode != code:
            raise ValueError("Unexpected planner exit code")
        return json.loads(proc.stdout)

    result = run(src, 0)
    if (
        result["frames"],
        result["seconds"],
        result["currency"],
        result["total"],
        result["remaining"],
        result["issues"],
    ) != (720, 30, "CNY", "3300.00", "200.00", []):
        raise ValueError("Unexpected sample totals")
    print(
        f"PASS   {result['frames']} frames / {result['seconds']:g} s / CNY {result['total']} / {result['remaining']} left"
    )
    removed = plan["shots"].pop()
    short = temp / "short.json"
    short.write_text(json.dumps(plan), encoding="utf-8")
    check = run(short, 1)
    if (
        check["frames"] != 576
        or len(check["issues"]) != 1
        or "-144" not in check["issues"][0]
    ):
        raise ValueError("Missing-shot check failed")
    print(
        f"CAUGHT remove {removed['id']} / {check['frames']} frames / {check['frames'] - plan['target_frames']} frames"
    )


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument(
        "--project", type=Path, help="Existing project folder, no overwrite"
    )
    args = ap.parse_args()
    try:
        with tempfile.TemporaryDirectory() as folder:
            temp = Path(folder)
            demo(install(temp), temp)
        if args.project:
            install(args.project)
            print("READY  .agents/skills/scene-to-shot/SKILL.md")
        else:
            print("DEMO   temporary project only")
    except FileExistsError:
        ap.error("Destination already exists. Existing files were left in place.")
    except (OSError, ValueError, KeyError, TypeError, IndexError) as error:
        ap.error(str(error))


if __name__ == "__main__":
    main()

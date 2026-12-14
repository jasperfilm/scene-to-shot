import hashlib
import json
import os
import runpy
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PKG = runpy.run_path(str(ROOT / "tools/package.py"))


class ReleaseTests(unittest.TestCase):
    def setUp(self):
        root = tempfile.TemporaryDirectory()
        self.addCleanup(root.cleanup)
        self.root = Path(root.name).resolve()
        self.project = self.root / "测试 My Film"
        self.project.mkdir()
        self.skill = self.project / ".agents/skills/scene-to-shot"

    def demo(self, *args, code=0):
        result = subprocess.run(
            [sys.executable, "-B", str(ROOT / "tools/demo.py"), *args],
            cwd=self.root,
            capture_output=True,
            encoding="utf-8",
            check=False,
            env=dict(os.environ, PYTHONIOENCODING="utf-8"),
        )
        self.assertEqual(result.returncode, code, result.stderr)
        return result.stdout

    def test_demo_matches_readmes(self):
        output = self.demo().strip()
        self.assertIn("-144 frames", output)
        for name in ("README.md", "README.en.md"):
            text = (ROOT / name).read_text(encoding="utf-8")
            self.assertIn(output, text)
            self.assertIn(PKG["RELEASE"], text)
        self.assertEqual(list(self.root.iterdir()), [self.project])

    def test_project_install(self):
        self.assertIn("READY", self.demo("--project", self.project))
        self.assertEqual(
            {
                p.relative_to(self.skill).as_posix(): p.read_bytes()
                for p in self.skill.rglob("*")
                if p.is_file()
            },
            {n: (ROOT / "scene-to-shot" / n).read_bytes() for n in PKG["SKILL"]},
        )
        original = self.skill / "SKILL.md"
        original.write_text("keep", encoding="utf-8")
        self.demo("--project", self.project, code=2)
        self.assertEqual(original.read_text(encoding="utf-8"), "keep")

    def test_linked_destination(self):
        other = self.root / "other"
        other.mkdir()
        try:
            (self.project / ".agents").symlink_to(other, target_is_directory=True)
        except OSError:
            self.skipTest("Cannot create symlinks")
        self.demo("--project", self.project, code=2)
        self.assertEqual(list(other.iterdir()), [])

    def test_missing_project(self):
        self.demo("--project", self.project / "missing", code=2)
        self.assertEqual(list(self.project.iterdir()), [])

    def test_archive_contents(self):
        dest = self.root / "build"
        PKG["build"](dest)
        files = PKG["read_files"]()
        sums = (dest / "SHA256SUMS").read_text(encoding="utf-8").splitlines()
        self.assertEqual(len(sums), 2)
        for row in sums:
            digest, name = row.split()
            path = dest / name
            self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(), digest)
            kit = name.startswith("scene-to-shot-kit-")
            prefix = "scene-to-shot-kit/" if kit else ""
            expected = {
                prefix + k: v
                for k, v in files.items()
                if kit or k.startswith("scene-to-shot/")
            }
            with zipfile.ZipFile(path) as z:
                self.assertEqual({n: z.read(n) for n in z.namelist()}, expected)

    def test_sample_timeline(self):
        plan = json.loads(
            (ROOT / "scene-to-shot/examples/plan.json").read_text(encoding="utf-8")
        )
        page = (ROOT / "docs/before-after.md").read_text(encoding="utf-8")
        frame = 0
        for shot in plan["shots"]:
            end = frame + shot["frames"]
            self.assertIn(
                f"| {shot['id']} | {frame / plan['fps']:g}–{end / plan['fps']:g} |",
                page,
            )
            frame = end
        self.assertEqual(frame, plan["target_frames"])

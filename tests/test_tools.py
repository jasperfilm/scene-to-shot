import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

BASE = Path(__file__).resolve().parents[1] / "scene-to-shot"
EX = BASE / "examples"


class ToolTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = Path(tmp.name).resolve()
        self.plan = json.loads((EX / "plan.json").read_text(encoding="utf-8"))
        self.src = self.dir / "notes.md"
        self.src.write_text("abcd鏡頭\n" + "隐私[A] [A]\n" * 22, encoding="utf-8-sig")

    def call(self, name, *args, code=0):
        p = subprocess.run(
            [
                sys.executable,
                "-B",
                str(BASE / "scripts" / (name + ".py")),
                *map(str, args),
            ],
            cwd=self.dir,
            check=False,
            capture_output=True,
            text=True,
            encoding="utf-8",
            timeout=10,
        )
        self.assertEqual(p.returncode, code, p.stderr + p.stdout)
        self.assertNotIn("Traceback", p.stderr)
        if code == 2:
            self.assertFalse(p.stdout)
            return
        return json.loads(p.stdout)

    def evaluate(self, code=0):
        path = self.dir / "x.json"
        path.write_text(json.dumps(self.plan), encoding="utf-8")
        return self.call("plan", path, "--json", code=code)

    def test_baseline(self):
        r = self.evaluate()
        self.assertEqual(
            (r["frames"], r["seconds"], r["total"], r["remaining"]),
            (720, 30, "3300.00", "200.00"),
        )
        self.assertEqual([x["start"] for x in r["timeline"]], [0, 120, 216, 384, 576])
        self.assertEqual(r["issues"], [])

    def test_fractional_rate(self):
        self.plan["fps"] = "24000/1001"
        self.assertEqual(self.evaluate()["seconds"], 30.03)

    def test_rounding(self):
        self.plan["costs"] = [{"item": "half", "rate": "0.01", "qty": "0.5"}] * 2
        self.assertEqual(self.evaluate()["subtotal"], "0.02")

    def test_frame_deficit(self):
        self.plan["shots"].pop()
        self.assertIn("-144", self.evaluate(1)["issues"][0])

    def test_overrun(self):
        self.plan["cap"] = "3000"
        self.assertEqual(self.evaluate(1)["remaining"], "-300.00")

    def test_bad_id(self):
        self.plan["shots"][1]["setup"] = "unknown"
        self.assertIn("unknown", self.evaluate(1)["issues"][0])

    def test_overlap_nonadjacent(self):
        self.plan["schedule"].append(
            {"id": "later", "start": 831, "end": 845, "resources": ["父"]}
        )
        self.assertIn("父", self.evaluate(1)["issues"][0])

    def test_unshared_overlap(self):
        self.plan["schedule"].append(
            {"id": "later", "start": 831, "end": 845, "resources": ["剪辑室"]}
        )
        self.assertFalse(self.evaluate()["issues"])

    def test_duplicate_and_negative(self):
        self.plan["shots"][1]["id"] = "12a"
        self.evaluate(2)
        self.plan["shots"][1]["id"] = "12b"
        self.plan["costs"][0]["rate"] = "-2"
        self.evaluate(2)

    def test_bad_input(self):
        for bad in ("0/0", None, -2, True, "nan"):
            self.plan["fps"] = bad
            self.evaluate(2)

    def test_plain_private(self):
        r = self.call("locate", self.src, "[A]")
        self.assertEqual(
            r["results"],
            [
                {
                    "id": 1,
                    "occurrences": 44,
                    "matching_lines": 22,
                    "lines": list(range(2, 22)),
                }
            ],
        )
        self.assertNotIn("隐私", str(r))
        self.assertNotIn("notes", str(r))

    def test_catalog(self):
        r = self.call(
            "locate", EX / "catalog.csv", "证件", "--class", "01", "--book", "渡船"
        )
        self.assertEqual(
            (r["scanned"], r["returned"], r["results"][0]["matching_lines"]), (1, 1, 7)
        )
        self.assertEqual(
            self.call("locate", EX / "catalog.csv", "--list", "--titles")["returned"], 4
        )

    def test_count_only(self):
        r = self.call("locate", self.src, "鏡頭|隐私", "--regex", "--count-only")
        self.assertEqual(
            r["results"], [{"id": 1, "occurrences": 23, "matching_lines": 23}]
        )

    def test_no_hit(self):
        self.assertEqual(self.call("locate", self.src, "nothing")["returned"], 0)

    def test_explicit_review(self):
        r = self.call("locate", self.src, "--id", 1, "--lines", "1:1")
        self.assertEqual(r["local_review"][0]["text"], "abcd鏡頭")
        self.call("locate", self.src, "--lines", "1:1", code=2)
        self.call("locate", self.src, "--id", 1, "--lines", "1:6", code=2)
        self.call("locate", self.src, "--id", 1, "--lines", "99:99", code=2)

    def test_refuse_malformed(self):
        self.call("locate", self.src, "(", "--regex", code=2)
        self.call("locate", self.src, " ", code=2)
        self.src.write_bytes(b"\xff")
        self.call("locate", self.src, "word", code=2)

    def test_traversal(self):
        path = self.dir / "files.csv"
        for name in ("../notes.md", str(self.src), "..\\secret.md"):
            path.write_text("category,title,path\n01,a," + name, encoding="utf-8")
            self.call("locate", path, "--list", code=2)

    def test_links(self):
        link = self.dir / "link.md"
        alias = self.dir / "alias"
        folder = self.dir / "lib"
        folder.mkdir()
        try:
            alias.symlink_to(folder, target_is_directory=True)
            link.symlink_to(self.src)
        except OSError:
            self.skipTest("此系统不支持创建符号链接")
        self.call("locate", link, "--list", code=2)
        (folder / "inside.md").write_text("x", encoding="utf-8")
        self.assertEqual(self.call("locate", alias / "inside.md", "x")["returned"], 1)
        cat = self.dir / "files.csv"
        cat.write_text("category,title,path\n01,a,alias/inside.md", encoding="utf-8")
        self.call("locate", cat, "--list", code=2)

    def test_workbooks(self):
        for mode, count in (
            ("write", 5),
            ("shoot", 7),
            ("doc", 4),
            ("study", 4),
            ("all", 16),
        ):
            data = subprocess.check_output(
                [sys.executable, "-B", str(BASE / "scripts/workbook.py"), mode],
                cwd=self.dir,
                encoding="utf-8",
            )
            titles = [line for line in data.splitlines() if line.startswith("# ")]
            self.assertEqual(len(titles), count)
            self.assertEqual(len(set(titles)), count)
        self.assertEqual(list(self.dir.iterdir()), [self.src])

    def test_public_archives(self):
        import runpy
        import zipfile

        copy = self.dir / "copy"
        files = runpy.run_path(str(BASE.parent / "tools/package.py"))["read_files"]()
        for name, raw in files.items():
            path = copy / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(raw)
        (copy / "scene-to-shot" / "extra.md").write_text("local-only", encoding="utf-8")
        root = self.dir / "out"
        cmd = [sys.executable, "-B", str(copy / "tools/package.py"), str(root)]
        subprocess.run(cmd, cwd=self.dir, check=True)
        bundles = list(root.glob("*.zip"))
        self.assertEqual(len(bundles), 2)
        for p in bundles:
            with zipfile.ZipFile(p) as archive:
                self.assertIsNone(archive.testzip())
                self.assertFalse(any("extra.md" in n for n in archive.namelist()))
                self.assertTrue(
                    any(
                        n.endswith("scene-to-shot/SKILL.md") for n in archive.namelist()
                    )
                )
        self.assertNotEqual(
            subprocess.run(
                cmd, check=False, cwd=self.dir, capture_output=True
            ).returncode,
            0,
        )

"""Check both personal workspaces in an isolated checkout."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class ProgressTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        for folder, key in (("practice", "E01"), ("challenges", "C01")):
            base = self.root / folder
            base.mkdir()
            (base / "run.py").write_bytes((ROOT / folder / "run.py").read_bytes())
            for kind in ("solutions", "starters"):
                (base / kind).mkdir()
                code = "return 1" if kind == "solutions" else "raise NotImplementedError"
                (base / kind / f"{key}.py").write_text(f"def solve(data):\n    {code}\n")
            checks = [{"input": [1], "expected": 1}]
            manifest = {key: checks if key == "E01" else {"title": "Sample", "cases": checks}}
            (base / "cases.json").write_text(json.dumps(manifest))

    def command(self, folder, *args, expected=0):
        result = subprocess.run([sys.executable, f"{folder}/run.py", *args], cwd=self.root,
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, expected, result.stdout + result.stderr)
        return result.stdout + result.stderr

    def test_only_personal_success_counts_and_edits_invalidate_it(self):
        for folder, subdir, key in (("practice", "answers", "E01"), ("challenges", "challenges", "C01")):
            with self.subTest(folder=folder):
                file = self.root / "work" / subdir / f"{key}.py"
                self.command(folder, "verify")
                self.command(folder, "reference", key)
                self.command(folder, "grade", key, "--submission", f"{folder}/solutions/{key}.py")
                self.assertIn(f"init {key}", self.command(folder, "status"))
                self.command(folder, "init", key)
                self.command(folder, "grade", key, expected=1)
                self.assertIn(f"grade {key}", self.command(folder, "status"))
                file.write_text("def solve(data): return 1\n")
                self.command(folder, "init", key, expected=2)
                self.command(folder, "grade", key)
                self.assertIn("Passed 1/1", self.command(folder, "status"))
                file.write_text("def solve(data): return 2\n")
                self.assertIn("Passed 0/1", self.command(folder, "status"))
                self.command(folder, "grade", key, expected=1)
                self.command(folder, "reference", key)
                self.assertIn("Passed 0/1", self.command(folder, "status"))

    def test_status_checks_the_cases_without_executing_saved_files(self):
        self.command("practice", "init", "E01")
        answer = self.root / "work/answers/E01.py"
        answer.write_text("open('ran', 'w').close()\ndef solve(data): return 1\n")
        self.command("practice", "grade", "E01")
        (self.root / "ran").unlink()
        manifest = self.root / "practice/cases.json"
        manifest.write_text(json.dumps({"E01": [{"input": [2], "expected": 1}]}))
        self.assertIn("Passed 0/1", self.command("practice", "status"))
        self.assertFalse((self.root / "ran").exists())

    def test_import_mistakes_and_input_type_changes_are_reported(self):
        self.command("practice", "init", "E01")
        path = self.root / "work/answers/E01.py"
        for code, reason in [
            ("def solve(:", "SyntaxError"),
            ("def answer(data): return 1", "solve(data)"),
            ("def solve(data): data[0] = True; return 1", "Input unchanged=False"),
        ]:
            path.write_text(code)
            output = self.command("practice", "grade", "E01", expected=1)
            self.assertIn(reason, output)
            self.assertNotIn("Traceback", output)

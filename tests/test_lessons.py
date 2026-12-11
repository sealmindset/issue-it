"""lessons.py: add, search, review, stats, in a temp data dir."""
import json
import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "support" / "scripts" / "lessons.py"
GOOD = {"repo": "rob/app", "issue": 4, "reported": "the export button does nothing",
        "was": "the export ran out of memory on big files", "fault": "code", "fix": "stream the export",
        "verified": "exported a 2 GB file and it downloaded", "plain": "Export failed on big files. It now streams.",
        "next_time": "Check the file size first."}


class Lessons(unittest.TestCase):
    def setUp(self):
        self.t = tempfile.mkdtemp()
        self.env = {**os.environ, "ISSUE_IT_HOME": self.t}

    def tearDown(self):
        shutil.rmtree(self.t)

    def run_it(self, *a, stdin=""):
        return subprocess.run(["python3", str(SCRIPT), *a], env=self.env, input=stdin, capture_output=True, text=True)

    def test_add_search_review(self):
        r = self.run_it("add", stdin=json.dumps(GOOD))
        self.assertEqual(r.stdout.strip(), "L0001", r.stderr)
        self.assertEqual(oct(os.stat(Path(self.t) / "lessons.jsonl").st_mode & 0o777), "0o600")
        self.assertEqual(json.loads(self.run_it("search", "export", "button").stdout)[0]["id"], "L0001")
        self.assertIn("L0001", self.run_it("list", "waiting").stdout)
        self.run_it("confirm", "L0001")
        self.assertNotIn("L0001", self.run_it("list", "waiting").stdout)
        self.run_it("ignore", "L0001")
        self.assertEqual(json.loads(self.run_it("search", "export").stdout), [])
        self.run_it("undo", "L0001")
        self.assertIn("L0001", self.run_it("list", "waiting").stdout)
        self.assertEqual(json.loads(self.run_it("stats").stdout)["repo"], {"rob/app": 1})

    def test_add_refuses_a_lesson_missing_fields_or_unchecked(self):
        self.assertNotEqual(self.run_it("add", stdin=json.dumps({**GOOD, "plain": ""})).returncode, 0)
        self.assertNotEqual(self.run_it("add", stdin=json.dumps({**GOOD, "fault": "luck"})).returncode, 0)
        self.assertNotEqual(self.run_it("add", stdin=json.dumps({**GOOD, "verified": "not recorded"})).returncode, 0)

    def test_unknown_command_refused(self):
        self.assertEqual(self.run_it("delete", "L0001").returncode, 1)
        self.assertEqual(self.run_it("list", "--all").returncode, 1)


if __name__ == "__main__":
    unittest.main()

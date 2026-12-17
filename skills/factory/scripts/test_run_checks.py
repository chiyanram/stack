"""Tests for run-checks.sh: run with `python3 -m unittest discover -s skills/factory/scripts -p 'test_*.py'`."""
import os
import shutil
import subprocess
import tempfile
import unittest

SCRIPT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "run-checks.sh")
SPEC = "# Spec\n\n## Acceptance criteria\n\nAC-1 — should hold a book when it is out\nAC-2 — should refuse a second hold\n"


class RunChecksTest(unittest.TestCase):
    def setUp(self):
        self.root = os.path.realpath(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.root)
        self.wt = os.path.join(self.root, "wt")
        self.out = os.path.join(self.root, "checks-1.md")
        self.spec = os.path.join(self.root, "spec.md")
        os.makedirs(self.wt)
        with open(self.spec, "w") as f:
            f.write(SPEC)
        self.git("init", "-q", "-b", "main")
        self.git("config", "user.email", "test@example.com")
        self.git("config", "user.name", "test")
        self.git("config", "commit.gpgsign", "false")
        self.write("src/test/HoldTest.java", "// AC-1 — should hold a book when it is out\n// AC-2 — should refuse a second hold\n")
        self.commit()

    def git(self, *args):
        return subprocess.run(["git", "-C", self.wt, *args], capture_output=True, text=True, check=True).stdout

    def write(self, name, text):
        path = os.path.join(self.wt, name)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w") as f:
            f.write(text)

    def commit(self):
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "change")

    def run_checks(self, *commands):
        result = subprocess.run(["bash", SCRIPT, self.wt, self.out, self.spec, "--", *commands], capture_output=True, text=True)
        with open(self.out) as f:
            return result.returncode, f.read()

    def test_green_when_every_command_passes_and_every_ac_is_cited(self):
        code, text = self.run_checks("true")
        self.assertEqual(code, 0)
        self.assertTrue(text.startswith("RESULT: GREEN\n"))
        self.assertIn("Every AC-n is cited by a test or check.", text)

    def test_red_when_a_command_fails(self):
        code, text = self.run_checks("true", "false")
        self.assertEqual(code, 1)
        self.assertTrue(text.startswith("RESULT: RED\n"))

    def test_blocked_when_a_command_cannot_run(self):
        code, text = self.run_checks("no-such-command-here")
        self.assertEqual(code, 2)
        self.assertTrue(text.startswith("RESULT: BLOCKED\n"))

    def test_red_when_an_ac_is_cited_only_in_a_document(self):
        self.write("src/test/HoldTest.java", "// AC-1 — should hold a book when it is out\n")
        self.write("docs/notes.md", "AC-2 — should refuse a second hold\n")
        self.commit()
        code, text = self.run_checks("true")
        self.assertEqual(code, 1)
        self.assertIn("AC-n that no test or check cites: AC-2", text)

    def test_red_before_any_command_when_the_worktree_is_not_the_commit(self):
        self.write("src/test/NewTest.java", "// not committed\n")
        code, text = self.run_checks("touch ran")
        self.assertEqual(code, 1)
        self.assertTrue(text.startswith("RESULT: RED"))
        self.assertFalse(os.path.exists(os.path.join(self.wt, "ran")))
        self.assertIn("uncommitted or untracked files", text)
        self.assertIn("NewTest.java", text)

    def test_a_check_file_with_no_test_in_its_path_counts(self):
        self.write("src/test/HoldTest.java", "// AC-1 — should hold a book when it is out\n")
        self.write("alerts/queries/second_hold.kql", "// AC-2 — should refuse a second hold\n")
        self.commit()
        code, text = self.run_checks("true")
        self.assertEqual(code, 0)

    def test_ac_10_does_not_count_for_ac_1(self):
        self.write("src/test/HoldTest.java", "// AC-10 — another\n// AC-2 — should refuse a second hold\n")
        self.commit()
        code, text = self.run_checks("true")
        self.assertEqual(code, 1)
        self.assertIn("cites: AC-1", text)


if __name__ == "__main__":
    unittest.main()

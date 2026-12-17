"""Tests for sort.py: run with `python3 -m unittest discover -s tests/ship -p 'test_*.py'`."""
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

SCRIPT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "skills", "ship", "scripts", "sort.py")


class SortTest(unittest.TestCase):
    def setUp(self):
        self.ship = tempfile.mkdtemp()
        os.makedirs(os.path.join(self.ship, "repos"))
        self.addCleanup(shutil.rmtree, self.ship)

    def profile(self, repo, stack_line):
        with open(os.path.join(self.ship, "repos", f"{repo}.md"), "w") as f:
            f.write(f"# {repo}\n\n## Ship\n\nforge: no remote\n{stack_line}\nguardrails: none\n")

    def sort(self, *repos):
        return subprocess.run([sys.executable, SCRIPT, self.ship, *repos], capture_output=True, text=True)

    def test_known_stack_one_repo_is_allowed(self):
        self.profile("svc", "stack: java=25, micronaut=5.2.9")
        result = self.sort("svc")
        self.assertEqual(result.returncode, 0)
        self.assertEqual(result.stdout, "short: allowed\n")

    def test_a_bulleted_stack_line_is_read(self):
        self.profile("svc", "- stack: java=25, micronaut=5.2.9")
        result = self.sort("svc")
        self.assertEqual(result.returncode, 0, result.stdout)

    def test_new_repo_with_unknown_stack_is_refused(self):
        self.profile("ship-verify", "stack: unknown")
        result = self.sort("ship-verify")
        self.assertEqual(result.returncode, 1)
        self.assertIn("short: no", result.stdout)
        self.assertIn("ship-verify: profile stack: unknown", result.stdout)

    def test_one_unknown_tool_is_refused(self):
        self.profile("svc", "stack: java=25, micronaut=unknown")
        result = self.sort("svc")
        self.assertEqual(result.returncode, 1)
        self.assertIn("svc: profile stack: micronaut unknown", result.stdout)

    def test_missing_stack_line_is_refused(self):
        self.profile("svc", "")
        self.assertEqual(self.sort("svc").returncode, 1)

    def test_two_repos_are_refused(self):
        self.profile("a", "stack: java=25")
        self.profile("b", "stack: java=25")
        result = self.sort("a", "b")
        self.assertEqual(result.returncode, 1)
        self.assertIn("the job touches 2 repos", result.stdout)

    def test_missing_profile_is_an_error(self):
        result = self.sort("ghost")
        self.assertEqual(result.returncode, 2)
        self.assertIn("no profile", result.stderr)


if __name__ == "__main__":
    unittest.main()

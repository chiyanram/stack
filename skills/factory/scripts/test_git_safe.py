"""Tests for git-safe.py: run with `python3 -m unittest discover -s skills/factory/scripts -p 'test_*.py'`."""
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

SCRIPT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "git-safe.py")


class GitSafeTest(unittest.TestCase):
    def setUp(self):
        self.root = os.path.realpath(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.root)
        self.wt = os.path.join(self.root, "svc.factory", "001-t1")
        self.plain = os.path.join(self.root, "svc")
        for repo in (self.wt, self.plain):
            os.makedirs(repo)
            self.git(repo, "init", "-q", "-b", "main")
            self.git(repo, "config", "user.email", "test@example.com")
            self.git(repo, "config", "user.name", "test")
            self.git(repo, "config", "commit.gpgsign", "false")
        with open(os.path.join(self.wt, "a.txt"), "w") as f:
            f.write("a\n")

    def git(self, repo, *args):
        return subprocess.run(["git", "-C", repo, *args], capture_output=True, text=True, check=True).stdout

    def safe(self, worktree, *args):
        return subprocess.run([sys.executable, SCRIPT, worktree, *args], capture_output=True, text=True)

    def test_add_and_commit_in_a_factory_worktree(self):
        self.assertEqual(self.safe(self.wt, "add", "a.txt").returncode, 0)
        self.assertEqual(self.safe(self.wt, "commit", "-q", "-m", "feat: a").returncode, 0)
        self.assertEqual(self.git(self.wt, "log", "--format=%s"), "feat: a\n")

    def test_read_verbs_run(self):
        result = self.safe(self.wt, "status", "--porcelain")
        self.assertEqual(result.returncode, 0)
        self.assertIn("a.txt", result.stdout)

    def test_merge_of_another_branch_runs(self):
        self.safe(self.wt, "add", "a.txt")
        self.safe(self.wt, "commit", "-q", "-m", "feat: a")
        self.git(self.wt, "checkout", "-q", "-b", "base-moved")
        with open(os.path.join(self.wt, "b.txt"), "w") as f:
            f.write("b\n")
        self.git(self.wt, "add", "b.txt")
        self.git(self.wt, "commit", "-q", "-m", "feat: b on the base")
        self.git(self.wt, "checkout", "-q", "main")
        result = self.safe(self.wt, "merge", "-q", "base-moved")
        self.assertEqual(result.returncode, 0)
        self.assertTrue(os.path.exists(os.path.join(self.wt, "b.txt")))

    def test_push_is_refused(self):
        result = self.safe(self.wt, "push", "origin", "commit")
        self.assertEqual(result.returncode, 2)
        self.assertIn("verb 'push' is not allowed", result.stderr)

    def test_output_argument_is_refused(self):
        result = self.safe(self.wt, "diff", f"--output={self.root}/x")
        self.assertEqual(result.returncode, 2)
        self.assertFalse(os.path.exists(os.path.join(self.root, "x")))

    def test_repo_outside_a_factory_folder_is_refused(self):
        result = self.safe(self.plain, "status")
        self.assertEqual(result.returncode, 2)
        self.assertIn("not inside a <repo>.factory folder", result.stderr)

    def test_subfolder_of_a_worktree_is_refused(self):
        sub = os.path.join(self.wt, "sub")
        os.makedirs(sub)
        result = self.safe(sub, "status")
        self.assertEqual(result.returncode, 2)
        self.assertIn("not the top of a git worktree", result.stderr)


if __name__ == "__main__":
    unittest.main()

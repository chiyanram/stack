"""Tests for git-safe.py: run with `python3 -m unittest discover -s tests/ship -p 'test_*.py'`."""
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

# The developer's own git config must not reach the test repos: core.fsmonitor leaves a socket and a daemon in each.
os.environ.update(GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1")

SCRIPT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "skills", "ship", "scripts", "git-safe.py")


class GitSafeTest(unittest.TestCase):
    def setUp(self):
        self.root = os.path.realpath(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.root)
        self.wt = os.path.join(self.root, "svc.ship", "001-t1")
        self.plain = os.path.join(self.root, "svc")
        os.makedirs(self.plain)
        self.git(self.plain, "init", "-q", "-b", "main")
        self.git(self.plain, "config", "user.email", "test@example.com")
        self.git(self.plain, "config", "user.name", "test")
        self.git(self.plain, "config", "commit.gpgsign", "false")
        self.git(self.plain, "commit", "-q", "--allow-empty", "-m", "chore: first")
        self.git(self.plain, "worktree", "add", "-q", self.wt, "-b", "ticket", "main")
        with open(os.path.join(self.wt, "a.txt"), "w") as f:
            f.write("a\n")

    def git(self, repo, *args):
        return subprocess.run(["git", "-C", repo, *args], capture_output=True, text=True, check=True).stdout

    def safe(self, worktree, *args):
        return subprocess.run([sys.executable, SCRIPT, worktree, *args], capture_output=True, text=True)

    def test_add_and_commit_in_a_ship_worktree(self):
        self.assertEqual(self.safe(self.wt, "add", "a.txt").returncode, 0)
        self.assertEqual(self.safe(self.wt, "commit", "-q", "-m", "feat: a").returncode, 0)
        self.assertEqual(self.git(self.wt, "log", "-1", "--format=%s"), "feat: a\n")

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
        self.git(self.wt, "checkout", "-q", "ticket")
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

    def test_repo_outside_a_ship_folder_is_refused(self):
        result = self.safe(self.plain, "status")
        self.assertEqual(result.returncode, 2)
        self.assertIn("not a worktree in the <repo>.ship folder beside its repo", result.stderr)

    def test_a_repo_in_any_folder_named_ship_is_refused(self):
        other = os.path.join(self.root, "evil.ship", "repo")
        os.makedirs(other)
        self.git(other, "init", "-q", "-b", "main")
        self.assertEqual(self.safe(other, "status").returncode, 2)

    def test_a_commit_or_merge_that_skips_the_hooks_is_refused(self):
        self.safe(self.wt, "add", "a.txt")
        for args in (["commit", "--no-verify", "-m", "x"], ["commit", "--no-veri", "-m", "x"], ["commit", "-n", "-m", "x"], ["commit", "-qnm", "x"],
                     ["merge", "--no-verify", "main"]):
            result = self.safe(self.wt, *args)
            self.assertEqual(result.returncode, 2, args)
            self.assertIn("--no-verify is not allowed", result.stderr)
        self.assertEqual(self.safe(self.wt, "commit", "-q", "-m", "fix: -n in the message, --no-verify too").returncode, 0)
        self.assertEqual(self.safe(self.wt, "merge", "-q", "-n", "main").returncode, 0)

    def test_a_merge_strategy_by_name_is_refused(self):
        for args in (["merge", "-s", "evil", "main"], ["merge", "-sevil", "main"], ["merge", "--strategy=evil", "main"]):
            self.assertEqual(self.safe(self.wt, *args).returncode, 2, args)

    def test_reading_outside_the_repo_is_refused(self):
        result = self.safe(self.wt, "diff", "--no-index", "/etc/hostname", "/dev/null")
        self.assertEqual(result.returncode, 2)
        self.assertEqual(self.safe(self.wt, "diff", "--ext-diff").returncode, 2)

    def test_a_path_outside_the_worktree_is_refused(self):
        outside = os.path.join(self.root, "outside.txt")
        with open(outside, "w") as f:
            f.write("secret\n")
        for args in (["diff", "/dev/null", outside], ["diff", "HEAD", "--", "../../outside.txt"], ["show", "~/x"]):
            result = self.safe(self.wt, *args)
            self.assertEqual(result.returncode, 2, args)
            self.assertNotIn("secret", result.stdout)
        self.assertEqual(self.safe(self.wt, "diff", "HEAD..main", "--", "a.txt").returncode, 0)
        self.assertEqual(self.safe(self.wt, "add", "a.txt").returncode, 0)
        self.assertEqual(self.safe(self.wt, "commit", "-q", "-m", "fix: read /etc and ../ paths").returncode, 0)

    def test_a_merge_strategy_option_runs(self):
        self.assertEqual(self.safe(self.wt, "merge", "-q", "-Xtheirs", "main").returncode, 0)

    def test_fsmonitor_in_the_config_does_not_run(self):
        marker = os.path.join(self.root, "ran")
        self.git(self.plain, "config", "core.fsmonitor", f"touch {marker}; false")
        self.assertEqual(self.safe(self.wt, "status", "--porcelain").returncode, 0)
        self.assertFalse(os.path.exists(marker))

    def test_subfolder_of_a_worktree_is_refused(self):
        sub = os.path.join(self.wt, "sub")
        os.makedirs(sub)
        result = self.safe(sub, "status")
        self.assertEqual(result.returncode, 2)
        self.assertIn("not the top of a git worktree", result.stderr)


if __name__ == "__main__":
    unittest.main()

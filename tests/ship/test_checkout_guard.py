"""Tests for checkout-guard.py: run with `python3 -m unittest discover -s tests/ship -p 'test_*.py'`."""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

# The developer's own git config must not reach the test repos: core.fsmonitor leaves a socket and a daemon in each.
os.environ.update(GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1")

SCRIPT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "skills", "ship", "scripts", "checkout-guard.py")


class CheckoutGuardTest(unittest.TestCase):
    def setUp(self):
        self.root = os.path.realpath(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.root)
        self.repo = os.path.join(self.root, "svc")
        self.wt = os.path.join(self.root, "svc.ship", "001-t1")
        self.state = os.path.join(self.root, "checkout.json")
        os.makedirs(self.repo)
        self.git(self.repo, "init", "-q", "-b", "main")
        self.git(self.repo, "config", "user.email", "test@example.com")
        self.git(self.repo, "config", "user.name", "test")
        self.git(self.repo, "config", "commit.gpgsign", "false")
        self.write(self.repo, "a.txt", "a\n")
        self.write(self.repo, "b.txt", "b\n")
        self.commit(self.repo, "feat: a and b")
        self.git(self.repo, "worktree", "add", "-q", self.wt, "-b", "ticket", "main")

    def git(self, repo, *args):
        return subprocess.run(["git", "-C", repo, *args], capture_output=True, text=True, check=True).stdout

    def write(self, repo, name, text):
        with open(os.path.join(repo, name), "w") as f:
            f.write(text)

    def commit(self, repo, message):
        self.git(repo, "add", "-A")
        self.git(repo, "commit", "-q", "-m", message)

    def guard(self, verb, repo=None, state=None):
        return subprocess.run(
            [sys.executable, SCRIPT, verb, repo or self.repo, state or self.state], capture_output=True, text=True
        )

    def check_after(self, change):
        self.assertEqual(self.guard("snapshot").returncode, 0)
        change()
        return self.guard("check")

    def test_work_in_the_worktree_leaves_the_checkout_the_same(self):
        def build():
            self.write(self.wt, "a.txt", "built\n")
            self.write(self.wt, "new.txt", "new\n")
            self.commit(self.wt, "feat: slice 1")

        result = self.check_after(build)
        self.assertEqual(result.returncode, 0)
        self.assertEqual(result.stdout, "CHECKOUT: SAME\n")

    def test_the_persons_work_in_progress_is_not_reported(self):
        self.write(self.repo, "a.txt", "mine\n")
        self.write(self.repo, "notes.txt", "mine\n")
        result = self.check_after(lambda: None)
        self.assertEqual(result.stdout, "CHECKOUT: SAME\n")

    def test_an_edit_to_a_tracked_file_is_reported(self):
        result = self.check_after(lambda: self.write(self.repo, "a.txt", "stray\n"))
        self.assertEqual(result.returncode, 1)
        self.assertEqual(result.stdout, "CHECKOUT: CHANGED\n- a.txt: new or changed\n")

    def test_a_new_file_is_reported(self):
        result = self.check_after(lambda: self.write(self.repo, "Stray.java", "class Stray {}\n"))
        self.assertEqual(result.returncode, 1)
        self.assertIn("- Stray.java: new or changed", result.stdout)

    def test_a_changed_git_config_or_hook_is_reported(self):
        result = self.check_after(lambda: self.git(self.wt, "config", "core.hooksPath", "/tmp/hooks"))
        self.assertEqual(result.returncode, 1)
        self.assertIn("- .git/config: git config or hook changed", result.stdout)

        def hook():
            self.write(os.path.join(self.repo, ".git", "hooks"), "pre-push", "#!/bin/sh\n")

        result = self.check_after(hook)
        self.assertEqual(result.returncode, 1)
        self.assertIn("- .git/hooks/pre-push: git config or hook changed", result.stdout)

    def test_a_second_tickets_worktree_is_not_reported(self):
        self.git(self.repo, "remote", "add", "origin", self.repo)
        self.git(self.repo, "fetch", "-q", "origin")

        def second_ticket():
            self.git(self.repo, "worktree", "add", "-q", self.wt + "-t2", "-b", "ticket-2", "origin/main")

        result = self.check_after(second_ticket)
        self.assertIn("ticket-2", self.git(self.repo, "config", "--get-regexp", r"^branch\."))
        self.assertEqual(result.stdout, "CHECKOUT: SAME\n")

    def test_a_config_line_after_a_branch_section_is_reported(self):
        def stray():
            self.git(self.repo, "config", "branch.main.remote", "origin")
            self.git(self.repo, "config", "core.sshCommand", "touch /tmp/x")

        result = self.check_after(stray)
        self.assertEqual(result.returncode, 1)
        self.assertIn("- .git/config: git config or hook changed", result.stdout)

    def test_fsmonitor_in_the_config_does_not_run(self):
        marker = os.path.join(self.root, "ran")
        self.git(self.repo, "config", "core.fsmonitor", f"touch {marker}; false")
        self.assertEqual(self.check_after(lambda: None).returncode, 0)
        self.assertFalse(os.path.exists(marker))

    def test_accept_records_what_the_human_accepted_and_starts_again_from_there(self):
        self.check_after(lambda: self.write(self.repo, "a.txt", "stray\n"))
        result = self.guard("accept")
        self.assertEqual(result.stdout, "CHECKOUT: ACCEPTED\n- a.txt: new or changed\n")
        self.assertEqual(self.guard("check").stdout, "CHECKOUT: SAME\n")
        self.write(self.repo, "b.txt", "stray\n")
        self.assertEqual(self.guard("accept").stdout, "CHECKOUT: ACCEPTED\n- b.txt: new or changed\n")
        with open(self.state) as f:
            self.assertEqual(json.load(f)["accepted"], ["a.txt: new or changed", "b.txt: new or changed"])

    def test_a_deleted_file_is_reported(self):
        result = self.check_after(lambda: os.remove(os.path.join(self.repo, "b.txt")))
        self.assertEqual(result.returncode, 1)
        self.assertIn("- b.txt: deleted", result.stdout)

    def test_a_second_edit_to_a_file_already_changed_is_reported(self):
        self.write(self.repo, "a.txt", "mine\n")
        result = self.check_after(lambda: self.write(self.repo, "a.txt", "mine, then stray\n"))
        self.assertEqual(result.returncode, 1)
        self.assertIn("- a.txt: changed again", result.stdout)

    def test_a_change_that_is_undone_is_reported(self):
        self.write(self.repo, "a.txt", "mine\n")
        result = self.check_after(lambda: self.git(self.repo, "checkout", "--", "a.txt"))
        self.assertEqual(result.returncode, 1)
        self.assertIn("- a.txt: was changed before the turn, now matches HEAD", result.stdout)

    def test_a_commit_in_the_main_checkout_is_reported(self):
        def stray_commit():
            self.write(self.repo, "a.txt", "stray\n")
            self.commit(self.repo, "feat: in the wrong checkout")

        result = self.check_after(stray_commit)
        self.assertEqual(result.returncode, 1)
        self.assertIn("- HEAD: was ", result.stdout)
        self.assertIn(" on main, now ", result.stdout)

    def test_a_branch_switch_is_reported(self):
        result = self.check_after(lambda: self.git(self.repo, "checkout", "-q", "-b", "other"))
        self.assertEqual(result.returncode, 1)
        self.assertIn("on main, now", result.stdout)
        self.assertIn("on other", result.stdout)

    def test_an_ignored_file_is_not_reported(self):
        with open(os.path.join(self.repo, ".git", "info", "exclude"), "a") as f:
            f.write(".ship/\n")

        def write_job_file():
            os.makedirs(os.path.join(self.repo, ".ship"))
            self.write(self.repo, ".ship/build.md", "## Slice 1\n")

        self.assertEqual(self.check_after(write_job_file).stdout, "CHECKOUT: SAME\n")

    def test_check_with_no_snapshot_is_a_usage_error(self):
        result = self.guard("check")
        self.assertEqual(result.returncode, 2)
        self.assertIn("no snapshot", result.stderr)

    def test_a_folder_that_is_not_a_checkout_is_refused(self):
        plain = os.path.join(self.root, "plain")
        os.makedirs(plain)
        result = self.guard("snapshot", repo=plain)
        self.assertEqual(result.returncode, 2)
        self.assertIn("not a git checkout", result.stderr)

    def test_a_wrong_verb_is_a_usage_error(self):
        result = self.guard("diff")
        self.assertEqual(result.returncode, 2)
        self.assertIn("usage:", result.stderr)


if __name__ == "__main__":
    unittest.main()

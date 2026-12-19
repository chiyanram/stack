"""Tests for ready.py: run with `python3 -m unittest discover -s tests/ship -p 'test_*.py'`."""
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

# The developer's own git config must not reach the test repos: core.fsmonitor leaves a socket and a daemon in each.
os.environ.update(GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1")

SCRIPT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "skills", "ship", "scripts", "ready.py")


class ReadyTest(unittest.TestCase):
    def setUp(self):
        self.root = tempfile.mkdtemp()
        self.wt = os.path.join(self.root, "wt")
        self.job = os.path.join(self.root, "job")
        self.ticket = os.path.join(self.job, "tickets", "t1")
        os.makedirs(self.wt)
        os.makedirs(os.path.join(self.ticket, "round-1"))
        self.git("init", "-q", "-b", "main")
        self.git("config", "user.email", "test@example.com")
        self.git("config", "user.name", "test")
        self.git("config", "commit.gpgsign", "false")
        self.commit_file("a.txt", "base\n")
        self.git("tag", "base")
        self.reviewed = self.commit_file("a.txt", "base\nchange\n")
        self.write(self.job, "spec.md", "# Spec\n\n## Decision spec-1\n\nRetry limit\n")
        self.write(self.job, "approval.md", "- spec-1: a (retry limit 3)\n")
        self.write(self.ticket, "build.md", "## Slice 1\n\nDone.\n")
        self.write(self.ticket, "checks-1.md", "RESULT: GREEN\n")
        self.review("code", "PASS", self.reviewed)

    def tearDown(self):
        shutil.rmtree(self.root)

    def git(self, *args):
        return subprocess.run(["git", "-C", self.wt, *args], check=True, capture_output=True, text=True).stdout.strip()

    def commit_file(self, name, text):
        self.write(self.wt, name, text)
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "change")
        return self.git("rev-parse", "HEAD")

    def write(self, folder, name, text):
        with open(os.path.join(folder, name), "w") as file:
            file.write(text)

    def review(self, lens, verdict, sha, round_n=1):
        folder = os.path.join(self.ticket, f"round-{round_n}")
        os.makedirs(folder, exist_ok=True)
        self.write(folder, f"review-{lens}.md", f"VERDICT: {verdict}\nReviewed: {sha}\n")

    def run_ready(self, base="base"):
        result = subprocess.run(
            [sys.executable, SCRIPT, "--job-dir", self.job, "--ticket-dir", self.ticket, "--wt", self.wt, "--base", base],
            capture_output=True,
            text=True,
        )
        return result.returncode, result.stdout, result.stderr

    def test_should_be_ready_when_every_check_holds(self):
        code, out, _ = self.run_ready()

        self.assertEqual((code, out), (0, "READY\n"))
        self.assertFalse(os.path.exists(os.path.join(self.ticket, "decision.md")))

    def test_should_escalate_when_a_choice_has_no_answer(self):
        self.write(self.ticket, "build.md", "## Slice 1\n\n## Decision build-1\n\nTurn on Rosetta?\n")

        code, out, _ = self.run_ready()

        self.assertEqual(code, 1)
        self.assertIn("Decision build-1 (build.md) has no `build-1: <answer>` line in approval.md", out)

    def test_should_escalate_when_a_review_is_not_pass(self):
        self.review("security", "CHANGES", self.reviewed)

        code, out, _ = self.run_ready()

        self.assertEqual(code, 1)
        self.assertIn("review-security.md is not PASS", out)

    def test_should_escalate_when_the_patch_changed_after_review(self):
        self.commit_file("a.txt", "base\nchange\nlater\n")

        code, out, _ = self.run_ready()

        self.assertEqual(code, 1)
        self.assertIn(f"the patch changed after review-code.md reviewed {self.reviewed[:7]}", out)

    def test_should_be_ready_when_only_the_base_moved(self):
        self.git("checkout", "-q", "-b", "other", "base")
        self.commit_file("b.txt", "unrelated\n")
        self.git("checkout", "-q", "main")
        self.git("tag", "-f", "base", "other")
        self.git("rebase", "-q", "base")
        self.review("code", "PASS", self.reviewed)

        code, out, _ = self.run_ready()

        self.assertEqual((code, out), (0, "READY\n"))

    def test_should_use_only_the_last_round(self):
        self.review("code", "CHANGES", self.reviewed, round_n=1)
        self.review("code", "PASS", self.reviewed, round_n=2)

        code, out, _ = self.run_ready()

        self.assertEqual((code, out), (0, "READY\n"))

    def test_should_escalate_when_the_last_checks_are_not_green(self):
        self.write(self.ticket, "checks-2.md", "RESULT: RED\n")

        code, out, _ = self.run_ready()

        self.assertEqual(code, 1)
        self.assertIn("checks-2.md is RESULT: RED", out)

    def test_should_escalate_when_a_finding_was_declined(self):
        self.write(self.ticket, "build.md", "## Round 1\n\nDeclined code-2: the retry is intended.\n")

        code, out, _ = self.run_ready()

        self.assertEqual(code, 1)
        self.assertIn("a finding was declined: Declined code-2", out)

    def test_should_exit_two_when_git_fails(self):
        code, _, err = self.run_ready(base="no-such-ref")

        self.assertEqual(code, 2)
        self.assertIn("ready: git rev-parse", err)

    def test_should_be_ready_with_no_go_file_when_nothing_was_asked(self):
        os.remove(os.path.join(self.job, "approval.md"))
        self.write(self.job, "spec.md", "# Spec\n\n## Decisions\n\nNone.\n")

        code, out, _ = self.run_ready()

        self.assertEqual(code, 0)
        self.assertEqual(out, "READY\n")

    def test_should_escalate_with_no_go_file_when_a_choice_is_open(self):
        os.remove(os.path.join(self.job, "approval.md"))

        code, out, _ = self.run_ready()

        self.assertEqual(code, 1)
        self.assertIn("Decision spec-1 (spec.md) has no `spec-1: <answer>` line in approval.md", out)

    def test_should_escalate_when_a_spec_choice_written_as_a_list_item_has_no_answer(self):
        self.write(self.job, "spec.md", "# Spec\n\n## Decisions\n\n- spec-1 Retry limit: a) 3 b) 5\n- spec-2 Queue name: a) dlq\n")

        code, out, _ = self.run_ready()

        self.assertEqual(code, 1)
        self.assertIn("Decision spec-2 (spec.md) has no `spec-2: <answer>` line in approval.md", out)
        self.assertNotIn("spec-1", out)

    def test_should_escalate_when_a_choice_is_named_in_go_but_not_answered(self):
        self.write(self.job, "approval.md", "Open: spec-1, the retry limit.\n")

        code, out, _ = self.run_ready()

        self.assertEqual(code, 1)
        self.assertIn("Decision spec-1", out)

    def test_should_escalate_when_a_finding_was_declined_in_a_ci_round(self):
        self.write(self.ticket, "build.md", "## Slice 1\n\nDone.\n\n## CI round 1\n\n- the flaky test: declined: it is not ours\n")

        code, out, _ = self.run_ready()

        self.assertEqual(code, 1)
        self.assertIn("a finding was declined", out)

    def test_should_refuse_a_base_that_is_an_option(self):
        target = os.path.join(self.root, "written")

        result = subprocess.run(
            [sys.executable, SCRIPT, "--job-dir", self.job, "--ticket-dir", self.ticket, "--wt", self.wt, f"--base=--output={target}"],
            capture_output=True,
            text=True,
        )
        code, err = result.returncode, result.stderr

        self.assertEqual(code, 2)
        self.assertIn("is not a base ref", err)
        self.assertFalse(os.path.exists(target))

    def test_should_ignore_the_word_declined_outside_a_round_section(self):
        self.write(self.ticket, "build.md", "## Slice 1\n\nAC-2: shouldReturnDeclinedWhenTheCardIsDeclined, the bank declined it.\n")

        code, out, _ = self.run_ready()

        self.assertEqual(code, 0)

    def test_should_ignore_a_name_that_only_contains_declined(self):
        self.write(self.ticket, "build.md", "## Round 1\n\n- code-1: fixed abc1234 (CardDeclinedTest now asserts the status)\n")

        code, out, _ = self.run_ready()

        self.assertEqual(code, 0)

    def test_should_ignore_the_word_declined_in_running_text_of_a_round(self):
        self.write(self.ticket, "build.md", "## Round 1\n\n- code-1: fixed abc1234, so a declined card now keeps AC-3's order unpaid\n")

        code, out, _ = self.run_ready()

        self.assertEqual(code, 0, out)

    def test_should_escalate_when_a_review_names_head_and_not_a_sha(self):
        self.review("code", "PASS", "HEAD")

        code, out, _ = self.run_ready()

        self.assertEqual(code, 1)
        self.assertIn("not a commit SHA", out)

    def test_should_escalate_when_an_answer_line_is_blank(self):
        self.write(self.job, "spec.md", "# Spec\n\n## Decisions\n\nspec-1: Which retry limit? a) 3 b) 5\nspec-2: Which queue?\n")
        self.write(self.job, "approval.md", "spec-1:\nspec-2: b\n")

        code, out, _ = self.run_ready()

        self.assertEqual(code, 1)
        self.assertIn("Decision spec-1", out)
        self.assertNotIn("Decision spec-2", out)

    def test_should_escalate_when_the_answer_copies_the_question(self):
        self.write(self.job, "spec.md", "# Spec\n\n## Decisions\n\n- spec-1: Which retry limit? a) 3 b) 5\n")
        self.write(self.job, "approval.md", "- spec-1: Which retry limit? a) 3 b) 5\n")

        code, out, _ = self.run_ready()

        self.assertEqual(code, 1)
        self.assertIn("Decision spec-1", out)


if __name__ == "__main__":
    unittest.main()

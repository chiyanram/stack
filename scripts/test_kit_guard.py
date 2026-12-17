"""Tests for kit-guard.py: run with `python3 -m unittest discover -s scripts -p 'test_*.py'`."""
import importlib.util
import io
import json
import os
import subprocess
import sys
import unittest
from unittest import mock

SCRIPT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "kit-guard.py")
SPEC = importlib.util.spec_from_file_location("kit_guard", SCRIPT)
guard = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(guard)

BODY = "\n\nWhat changed and why.\n\nCo-Authored-By: A <a@example.com>\n"


def hook(mode, tool_input):
    """Run main() as a hook does: the payload on stdin; return (exit code, stderr)."""
    payload = json.dumps({"cwd": guard.ROOT, "tool_input": tool_input})
    err = io.StringIO()
    with mock.patch("sys.stdin", io.StringIO(payload)), mock.patch("sys.stderr", err):
        code = guard.main([mode])
    return code, err.getvalue()


class MessageTest(unittest.TestCase):
    def test_full_conventional_commit_passes(self):
        self.assertEqual(guard.message_problems("feat(factory): add a gate" + BODY), [])
        self.assertEqual(guard.message_problems("chore: drop the benchmarks" + BODY), [])
        self.assertEqual(guard.message_problems("fix(install)!: rename a flag" + BODY), [])

    def test_subject_without_a_type_fails(self):
        problems = guard.message_problems("Add a gate" + BODY)
        self.assertEqual(len(problems), 1)
        self.assertIn("Conventional Commits type", problems[0])

    def test_unknown_type_fails(self):
        self.assertTrue(guard.message_problems("feature(factory): add a gate" + BODY))

    def test_trailers_alone_are_no_body(self):
        problems = guard.message_problems("feat: add a gate\n\nCo-Authored-By: A <a@example.com>\n")
        self.assertEqual(problems, ["no body: say what changed and why below the subject"])

    def test_body_line_that_looks_like_a_label_counts(self):
        self.assertEqual(guard.message_problems("feat: add a gate\n\nUnproven: no job has run it.\n"), [])

    def test_body_must_follow_a_blank_line(self):
        problems = guard.message_problems("feat: add a gate\nWhat changed.\n")
        self.assertEqual(problems, ["line 2 is not blank: put a blank line between the subject and the body"])


class EditTest(unittest.TestCase):
    def test_generated_agent_is_refused(self):
        code, err = hook("pre-edit", {"file_path": os.path.join(guard.ROOT, ".claude/agents/builder.md")})
        self.assertEqual(code, 2)
        self.assertIn("workers/<name>.md", err)
        code, _ = hook("pre-edit", {"file_path": os.path.join(guard.ROOT, ".github/agents/builder.agent.md")})
        self.assertEqual(code, 2)

    def test_skill_through_a_host_link_is_allowed(self):
        path = os.path.join(guard.ROOT, ".claude/skills/factory/SKILL.md")
        self.assertEqual(hook("pre-edit", {"file_path": path}), (0, ""))

    def test_new_file_in_a_host_folder_is_refused(self):
        code, _ = hook("pre-edit", {"file_path": os.path.join(guard.ROOT, ".agents/skills/new/SKILL.md")})
        self.assertEqual(code, 2)

    def test_source_and_outside_paths_are_allowed(self):
        self.assertEqual(hook("pre-edit", {"file_path": os.path.join(guard.ROOT, "workers/builder.md")}), (0, ""))
        self.assertEqual(hook("pre-edit", {"file_path": "/etc/hosts"}), (0, ""))

    def test_post_edit_picks_the_checks_the_path_needs(self):
        calls = []
        ok = lambda name: (lambda *a, **k: calls.append(name) or (True, ""))
        with mock.patch.object(guard, "sync", ok("sync")), mock.patch.object(guard, "packs", ok("packs")), \
                mock.patch.object(guard, "suite", lambda folder, pattern="test_*.py": calls.append(pattern) or (True, "")):
            self.assertEqual(guard.post_edit("skills/factory/scripts/spec-lint.py"), [])
            self.assertEqual(calls, ["sync", "test_spec_lint.py"])
            calls.clear()
            guard.post_edit("skills/factory/references/stack/java.md")
            self.assertEqual(calls, ["sync", "packs"])
            calls.clear()
            guard.post_edit("scripts/sync.py")
            self.assertEqual(calls, ["test_*.py"])
            calls.clear()
            guard.post_edit("README.md")
            self.assertEqual(calls, [])

    def test_post_edit_reports_a_failure(self):
        with mock.patch.object(guard, "sync", lambda *a: (False, "STRUCTURE: workers/x.md has no ## Do")):
            failures = guard.post_edit("workers/x.md")
        self.assertEqual(len(failures), 1)
        self.assertIn("## Do", failures[0])


class CommitTest(unittest.TestCase):
    def test_only_git_commit_runs_the_checks(self):
        with mock.patch.object(guard, "pre_commit", lambda: ["boom"]):
            self.assertEqual(hook("pre-commit", {"command": "git status"}), (0, ""))
            self.assertEqual(hook("pre-commit", {"command": "git add -A && git commit -m x"})[0], 2)
            self.assertEqual(hook("pre-commit", {"command": "git -C . commit --amend"})[0], 2)
            self.assertEqual(hook("pre-commit", {"command": "git commit-tree abc"}), (0, ""))

    def test_post_commit_asks_for_an_amend(self):
        with mock.patch.object(guard, "head_message", lambda: "wip\n"):
            code, err = hook("post-commit", {"command": "git commit -m wip"})
        self.assertEqual(code, 2)
        self.assertIn("git commit --amend", err)

    def test_post_commit_skips_a_merge(self):
        with mock.patch.object(guard, "head_message", lambda: None):
            self.assertEqual(hook("post-commit", {"command": "git commit --no-edit"}), (0, ""))


if __name__ == "__main__":
    unittest.main()

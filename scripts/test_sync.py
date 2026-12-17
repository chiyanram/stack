"""Tests for sync.py's skill lint: run with `python3 -m unittest discover -s scripts -p 'test_*.py'`."""
import importlib.util
import os
import shutil
import tempfile
import unittest
import warnings

SCRIPT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sync.py")
SPEC = importlib.util.spec_from_file_location("sync", SCRIPT)
sync = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(sync)

SKILL = """---
name: demo
description: Use when a test needs a skill.
---
# Demo

{body}

## Gotchas

- none

## Files

{files}
"""


class SkillLintTest(unittest.TestCase):
    def setUp(self):
        warnings.simplefilter("ignore", ResourceWarning)  # sync.py reads with open(path).read()
        self.folder = os.path.join(tempfile.mkdtemp(), "demo")
        self.addCleanup(shutil.rmtree, os.path.dirname(self.folder))
        os.makedirs(self.folder)
        with open(os.path.join(self.folder, "ship.md"), "w") as f:
            f.write("# Ship\n")

    def lint(self, body="", files="- none"):
        with open(os.path.join(self.folder, "SKILL.md"), "w") as f:
            f.write(SKILL.format(body=body, files=files))
        return sync.lint_skill(self.folder)

    def test_a_file_the_skill_links_is_named(self):
        self.assertEqual(self.lint(body="Follow [ship.md](ship.md)."), [])
        self.assertEqual(self.lint(files="- `ship.md`: read it at the push."), [])

    def test_a_longer_name_or_another_folders_file_does_not_name_it(self):
        for body in ("Read the starship.md notes.", "See other/ship.md.", "Keep ship.md.bak."):
            problems = self.lint(body=body)
            self.assertEqual(len(problems), 1, body)
            self.assertIn("must say when to load ship.md", problems[0])

    def test_only_spec_fields_and_disable_model_invocation_are_allowed(self):
        path = os.path.join(self.folder, "SKILL.md")
        self.lint(body="Follow [ship.md](ship.md).")
        text = open(path).read()
        with open(path, "w") as f:
            f.write(text.replace("description:", "disable-model-invocation: true\ndescription:", 1))
        self.assertEqual(sync.lint_skill(self.folder), [])
        with open(path, "w") as f:
            f.write(text.replace("description:", "user-invocable: false\ndescription:", 1))
        problems = sync.lint_skill(self.folder)
        self.assertEqual(len(problems), 1)
        self.assertIn("user-invocable", problems[0])


if __name__ == "__main__":
    unittest.main()

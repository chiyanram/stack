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


AGENT = """---
name: demo
description: Use for a test. {writes}
tools: Read, Write
model: {model}
---
## Inputs
x
## Read
x
## Do
x
## Write
Write only `ROUND_DIR/review-LENS.md`.
## Stop
x
"""


class AgentLintTest(unittest.TestCase):
    def lint(self, writes="Writes ROUND_DIR/review-<lens>.md.", model="sonnet"):
        root = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, root)
        path = os.path.join(root, "demo.md")
        with open(path, "w") as f:
            f.write(AGENT.format(writes=writes, model=model))
        return sync.lint_agent(path)

    def test_an_agent_names_the_file_it_writes(self):
        self.assertEqual(self.lint(), [])
        self.assertIn("must say 'Writes <file>.'", self.lint(writes="Reviews code.")[0])
        self.assertIn("## Write does not name it", self.lint(writes="Writes notes.md.")[0])

    def test_an_agent_runs_on_a_known_model(self):
        self.assertIn("model must be one of", self.lint(model="gpt")[0])


class TextLintTest(unittest.TestCase):
    """Each check: a clean tree passes, one planted violation fails with a message that names the fix."""

    def setUp(self):
        self.root = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.root)
        warnings.simplefilter("ignore", ResourceWarning)

    def write(self, rel, text):
        path = os.path.join(self.root, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w") as f:
            f.write(text)

    def test_a_relative_link_must_resolve(self):
        self.write("skills/demo/push.md", "# Push\n")
        self.write("skills/demo/SKILL.md", "See [push.md](push.md), [web](https://x.io), [spec](JOB_DIR/spec.md).\n"
                   "```\n[fenced](nowhere.md)\n```\n")
        self.assertEqual(sync.lint_links(self.root), [])
        self.write("skills/demo/tickets.md", "See [ship.md](ship.md#checks).\n")
        problems = sync.lint_links(self.root)
        self.assertEqual(problems, ["skills/demo/tickets.md:1: link to ship.md#checks, which does not exist"])

    def test_skill_and_agent_text_names_no_host_tool(self):
        self.write("skills/demo/SKILL.md", "Write the hand-off to a file.\n")
        self.write("docs/hosts.md", "Claude Code has SendMessage.\n")  # docs may name host tools
        self.assertEqual(sync.lint_host_tools(self.root), [])
        self.write("workers/demo.md", "Spawn both in one message.\n")
        self.assertIn("workers/demo.md:1: names a host tool", sync.lint_host_tools(self.root)[0])

    def test_docs_hold_no_job_facts(self):
        self.write("docs/guide.md", "Ship runs the checks, then asks to push. Use python3.\n")
        self.write("skills/demo/SKILL.md", "Since agent 3.4.0 the default changed.\n")  # skills may cite versions
        self.assertEqual(sync.lint_job_facts(self.root), [])
        for line, what in (("Shipped 2026-12-17.", "a date"), ("Needs gh 2.40.1.", "a version"),
                           ("Fixed in #12.", "a pull request number"), ("See job 007-retry-limit.", "a job id")):
            self.write("docs/guide.md", line + "\n")
            self.assertIn(f"holds {what}", " ".join(sync.lint_job_facts(self.root)), line)

    def test_a_diagram_keeps_its_source(self):
        self.write("docs/diagrams/loop.svg", "<svg/>")
        self.write("docs/diagrams/loop.excalidraw", "{}")
        self.assertEqual(sync.lint_diagrams(self.root), [])
        self.write("docs/diagrams/review.svg", "<svg/>")
        self.assertEqual(sync.lint_diagrams(self.root),
                         ["docs/diagrams/review.svg: needs docs/diagrams/review.excalidraw next to it"])

    def test_an_enforced_tag_names_a_listed_check(self):
        self.write("skills/java-guardrails/references/rule-map.md", "x → PMD:ExhaustiveSwitchHasDefault\n")
        self.write("skills/ship/rules/index.md", "- format: [enforced: tool:check]\n")
        self.write("skills/ship/rules/java.md", "- rule [enforced: pmd:ExhaustiveSwitchHasDefault]\n")
        self.assertEqual(sync.lint_enforced_tags(self.root), [])
        self.write("skills/ship/rules/java.md", "- rule [enforced: pmd:NoSuchCheck]\n")
        self.assertIn("[enforced: pmd:NoSuchCheck] is not in", sync.lint_enforced_tags(self.root)[0])

    def test_the_kit_itself_passes(self):
        for check in (sync.lint_links, sync.lint_host_tools, sync.lint_job_facts, sync.lint_diagrams,
                      sync.lint_enforced_tags):
            self.assertEqual(check(), [], check.__name__)



AGENT = """---
name: demo
description: {description}
tools: Read
model: sonnet
---
## Inputs

- none

## Read

- none

## Do

- none

## Write

- x.md

## Stop

- none
"""


class AgentLintTest(unittest.TestCase):
    def setUp(self):
        warnings.simplefilter("ignore", ResourceWarning)
        self.dir = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.dir)

    def lint(self, description):
        path = os.path.join(self.dir, "demo.md")
        with open(path, "w") as f:
            f.write(AGENT.format(description=description))
        return sync.lint_agent(path)

    def test_a_description_with_a_colon_must_be_quoted(self):
        problems = self.lint("Use for one lens: code. Writes x.md.")
        self.assertTrue(any("description holds ': ', so quote it" in p for p in problems), problems)
        self.assertEqual(self.lint('"Use for one lens: code. Writes x.md."'), [])


class PathRuleLintTest(unittest.TestCase):
    def test_a_rule_needs_only_paths_and_a_title(self):
        folder = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, folder)
        path = os.path.join(folder, "java-tests.md")
        cases = [('---\npaths: "**/*.java"\n---\n# Java\n', 0), ('---\napplyTo: "**/*.java"\n---\n# Java\n', 1),
                 ('---\npaths: "**/*.java"\n---\nno title\n', 1)]
        for text, count in cases:
            with open(path, "w") as f:
                f.write(text)
            self.assertEqual(len(sync.lint_path_rule(path)), count, text)


class ReviewGuideTest(unittest.TestCase):
    def setUp(self):
        warnings.simplefilter("ignore", ResourceWarning)
        self.root = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.root)
        os.makedirs(os.path.join(self.root, "skills", "ship", "assets"))

    def write(self, rel, text):
        with open(os.path.join(self.root, rel), "w") as f:
            f.write(text)

    def test_only_the_intro_line_may_differ(self):
        self.write("skills/ship/assets/REVIEW.md", "# Review\n\nTemplate intro.\n\n- No nits.\n")
        self.write("REVIEW.md", "# Review\n\nThe kit's intro.\n\n- No nits.\n")
        self.assertEqual(sync.lint_review_guide(self.root), [])
        self.write("REVIEW.md", "# Review\n\nThe kit's intro.\n\n- Nits are fine.\n")
        self.assertEqual(len(sync.lint_review_guide(self.root)), 1)


if __name__ == "__main__":
    unittest.main()

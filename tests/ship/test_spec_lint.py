"""Tests for spec-lint.py: run with `python3 -m unittest discover -s tests/ship -p 'test_*.py'`."""
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

SCRIPT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "skills", "ship", "scripts", "spec-lint.py")

SPEC = """# Spec

## Goal

A member can reserve a book that is out.

## Out of scope

- Email reminders, assumed.

## Current behaviour

none

## New behaviour

- A member joins the queue for a book that is out (AC-1).

## Must not change

- AC-2 (guard)

## Acceptance criteria

AC-1 — should add the member to the queue when they reserve a book that is out
  Given book 42 is out
  When  a member reserves it
  Then  the member is last in the queue for book 42

AC-2 — should keep a book on the shelf available when nobody reserved it
  Given book 7 is on the shelf
  When  a member opens it
  Then  it shows "available"

## Decisions

none

## Defaults

- The queue is first in, first out, from research.md Q2.
- A member may hold 5 reservations,
  assumed.

## Seams

- POST /books/{id}/reservations

## Tickets

- `t1` library-api: Reserve a book that is out. AC-1, AC-2. after: none
"""

DESIGN = """# Design

## Rejected shape

Rejected shape: a queue column on the book row — two writers would own one field.

## File tree

```diff
+ src/main/java/Reservations.java   the queue
+ src/test/java/ReservationsTest.java   AC-1, AC-2
```

## Slices

Slice 1: A member reserves a book that is out
  Delivers: AC-1, AC-2
  Automated: ./gradlew test --tests ReservationsTest
  Manual: curl -X POST /books/42/reservations, then see the reservation listed
"""

SHORT_SPEC = """# Spec

## Goal

Rates show 4 decimals.

## Acceptance criteria

AC-1 — should show 4 decimals when a rate is formatted
  Given the rate 1.23456
  When  it is formatted
  Then  the text is "1.2346"

## Seams

- RateFormatter.format

## Slices

Slice 1: Four decimals
  Delivers: AC-1
  Files: src/main/java/RateFormatter.java, src/test/java/RateFormatterTest.java
  Automated: ./gradlew test --tests RateFormatterTest
  Manual: none
"""


class SpecLintTest(unittest.TestCase):
    def setUp(self):
        self.job = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.job)

    def lint(self, spec=SPEC, design=DESIGN):
        with open(os.path.join(self.job, "spec.md"), "w") as f:
            f.write(spec)
        if design is not None:
            with open(os.path.join(self.job, "design.md"), "w") as f:
                f.write(design)
        return subprocess.run([sys.executable, SCRIPT, self.job], capture_output=True, text=True)

    def assert_fails(self, result, *words):
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertTrue(result.stdout.startswith("LINT: FAIL\n"), result.stdout)
        for word in words:
            self.assertIn(word, result.stdout)

    def test_clean_spec_and_design_pass(self):
        result = self.lint()
        self.assertEqual((result.returncode, result.stdout), (0, "LINT: PASS\n"), result.stderr)

    def test_clean_short_job_passes_with_files_in_its_slices(self):
        result = self.lint(SHORT_SPEC, None)
        self.assertEqual((result.returncode, result.stdout), (0, "LINT: PASS\n"), result.stderr)

    def test_missing_spec_is_a_usage_error(self):
        result = subprocess.run([sys.executable, SCRIPT, self.job], capture_output=True, text=True)
        self.assertEqual(result.returncode, 2)
        self.assertIn("no spec.md", result.stderr)

    def test_ac_without_then_fails(self):
        self.assert_fails(self.lint(SPEC.replace('  Then  it shows "available"\n', "")), "AC-2 has no Then")

    def test_ac_behind_a_bullet_fails(self):
        self.assert_fails(self.lint(SPEC.replace("AC-1 — should add", "- AC-1 — should add")), "AC-1 does not start its line")

    def test_no_ac_at_all_fails(self):
        spec = SHORT_SPEC.replace("AC-1 — should show 4 decimals when a rate is formatted\n", "The rate shows 4 decimals.\n")
        self.assert_fails(self.lint(spec.replace("Delivers: AC-1", "Delivers: all of it"), None), "no `AC-n` line", "Slice 1 names no AC-n")

    def test_duplicate_ac_number_fails(self):
        self.assert_fails(self.lint(SPEC.replace("AC-2 — should keep", "AC-1 — should keep")), "AC-1 is written twice")

    def test_ac_with_no_slice_fails(self):
        self.assert_fails(self.lint(design=DESIGN.replace("Delivers: AC-1, AC-2", "Delivers: AC-1")), "no slice delivers AC-2")

    def test_slice_naming_an_unknown_ac_fails(self):
        self.assert_fails(self.lint(design=DESIGN.replace("AC-1, AC-2\n  Auto", "AC-1, AC-2, AC-9\n  Auto")), "design.md: names AC-9")

    def test_slice_without_command_or_manual_fails(self):
        design = DESIGN.replace("  Automated: ./gradlew test --tests ReservationsTest\n", "  Verification: tests pass\n")
        self.assert_fails(self.lint(design=design), "Slice 1 has no `Automated:` line")
        design = DESIGN.replace("  Manual: curl -X POST /books/42/reservations, then see the reservation listed\n", "")
        self.assert_fails(self.lint(design=design), "Slice 1 has no `Manual:` line", "`Manual: none`")

    def test_design_without_slices_fails(self):
        self.assert_fails(self.lint(design=DESIGN.split("## Slices")[0]), "design.md: no `## Slices` section")

    def test_slice_after_a_one_way_slice_fails(self):
        design = DESIGN + ("  ONE-WAY: drops the old column\n"
                           "Slice 2: Show the queue\n  Delivers: AC-2\n  Automated: ./gradlew test\n  Manual: none\n")
        self.assert_fails(self.lint(design=design), "Slice 2 follows a ONE-WAY slice")

    def test_one_way_slice_of_an_earlier_ticket_does_not_block_the_next_ticket(self):
        design = DESIGN + ("  ONE-WAY: drops the old column (spec-1)\n\n### t2\n\n"
                           "Slice 1: Show the queue\n  Delivers: AC-2\n  Automated: ./gradlew test\n  Manual: none\n")
        design = design.replace("Rejected shape: a queue", "Rejected shape: none for t2 — one shape fits.\nRejected shape: a queue")
        spec = SPEC.replace("## Decisions\n\nnone", "## Decisions\n\n- spec-1: drop the old column now? a) yes b) later. Recommend a.")
        spec += "- `t2` library-ui: Show the queue. AC-2. after: t1\n"
        result = self.lint(spec, design)
        self.assertEqual((result.returncode, result.stdout), (0, "LINT: PASS\n"), result.stderr)

    def test_a_one_way_mark_needs_its_decision(self):
        design = DESIGN + "  ONE-WAY: drops the old column\n"
        self.assert_fails(self.lint(design=design), "a ONE-WAY mark names no Decision")
        design = DESIGN + "  ONE-WAY: drops the old column (spec-1)\n"
        self.assert_fails(self.lint(design=design), "a ONE-WAY mark names no Decision")

    def test_goal_seams_and_file_tree_are_required(self):
        spec = SPEC.replace("## Goal\n\nA member can reserve a book that is out.\n", "").replace("- POST /books/{id}/reservations\n", "")
        design = DESIGN.split("## File tree")[0] + "## Slices" + DESIGN.split("## Slices")[1]
        self.assert_fails(self.lint(spec, design), "no `## Goal` section", "no `## Seams` section", "no `## File tree` section")

    def test_unmarked_default_fails(self):
        spec = SPEC.replace("  assumed.\n", "  because five is plenty.\n")
        self.assert_fails(self.lint(spec), "a Default has no mark", "A member may hold 5 reservations")

    def test_ticket_without_after_fails(self):
        self.assert_fails(self.lint(SPEC.replace(" after: none", "")), "ticket t1 has no `after:` line")

    def test_design_with_fewer_rejected_shapes_than_tickets_fails(self):
        spec = SPEC + "- `t2` library-ui: Show the queue. AC-2. after: t1\n"
        self.assert_fails(self.lint(spec), "1 `Rejected shape:` line(s) for 2 ticket(s)")

    def test_file_path_in_the_spec_fails(self):
        spec = SPEC.replace("- POST /books/{id}/reservations", "- POST /books/{id}/reservations in src/main/java/Reservations.java")
        self.assert_fails(self.lint(spec), "the file path `src/main/java/Reservations.java`", "Move file paths to design.md")

    def test_code_block_in_the_spec_fails(self):
        spec = SPEC.replace("## Decisions", "```java\nvoid reserve(BookId id);\n```\n\n## Decisions")
        self.assert_fails(self.lint(spec), "a `java` code block")

    def test_a_ticket_needs_the_word_after_itself(self):
        self.assert_fails(self.lint(SPEC.replace(" after: none", " Thereafter: nothing.")), "ticket t1 has no `after:` line")

    def test_code_in_a_block_with_no_language_fails(self):
        spec = SPEC.replace("## Decisions", "```\nvoid reserve(BookId id);\n```\n\n## Decisions")
        self.assert_fails(self.lint(spec), "code block")

    def test_a_media_type_is_not_a_path(self):
        spec = SPEC.replace("- POST /books/{id}/reservations", "- POST /books/{id}/reservations takes application/vnd.api+json and answers text/x.csv")
        result = self.lint(spec)
        self.assertEqual((result.returncode, result.stdout), (0, "LINT: PASS\n"), result.stderr)

    def test_a_link_and_a_default_source_file_are_not_paths(self):
        spec = SPEC.replace("from research.md Q2", "from config/queue.yml")
        spec = spec.replace("- Email reminders, assumed.", "- Email reminders (https://example.com/docs/queues.html), assumed.")
        result = self.lint(spec)
        self.assertEqual((result.returncode, result.stdout), (0, "LINT: PASS\n"), result.stderr)


if __name__ == "__main__":
    unittest.main()

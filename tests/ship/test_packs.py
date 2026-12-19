"""Tests for packs.py: run with `python3 -m unittest discover -s tests/ship -p 'test_*.py'`."""
import os
import tempfile
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "skills", "ship", "scripts"))
import packs  # noqa: E402


def write(path, text):
    with open(path, "w") as f:
        f.write(text)


def read(path):
    with open(path) as f:
        return f.read()

PACK = """# Demo pack

Load when: `**/host.json`, `**/src/main/java/**/*.java`.

## Rules

- Always rule. [lens: code] [source: x]
- Micronaut 5 only. [lens: code] [applies: micronaut>=5] [source: x]
- Before Java 24. [lens: code] [applies: java<24] [source: x]
- Flex or premium. [lens: observability] [applies: plan=flex|premium] [source: x]
- JUnit 5 line. [lens: code] [applies: junit=5] [source: x]
- Security rule. [lens: security] [source: x]
- Built rule. [lens: code] [enforced: archunit:someRule] [source: x]

## Taste

- A taste rule. [lens: code] [source: x]
"""


class PacksTest(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp()
        write(os.path.join(self.dir, "demo.md"), PACK)
        write(os.path.join(self.dir, "index.md"), "# index\n")
        self.packs = packs.load_packs(self.dir)

    def run_select(self, files, stack, lens="all", every=False):
        chosen, rules, notes, unknown, _, _ = packs.select(self.packs, files, stack, lens, every)
        return chosen, [r["text"].split(".")[0][2:] for _, r in rules], [r["text"].split(".")[0][2:] for _, r in notes], unknown

    def test_globs_select_the_pack_only_for_matching_paths(self):
        self.assertEqual(self.run_select(["host.json"], {})[0], ["demo"])
        self.assertEqual(self.run_select(["a/b/src/main/java/x/Y.java"], {})[0], ["demo"])
        self.assertEqual(self.run_select(["README.md", "src/test/java/Y.java"], {})[0], [])

    def test_versions_lens_and_notes_filter_the_rules(self):
        stack = {"micronaut": "4.10.2", "java": "21", "plan": "premium", "junit": "5.14.5"}
        _, rules, notes, unknown = self.run_select(["host.json"], stack)
        self.assertEqual(rules, ["Always rule", "Before Java 24", "Flex or premium", "JUnit 5 line", "Security rule", "Built rule"])
        self.assertEqual(notes, ["A taste rule"])
        self.assertEqual(unknown, {})
        _, rules, _, _ = self.run_select(["host.json"], stack, lens="security")
        self.assertEqual(rules, ["Security rule"])

    def test_unknown_version_skips_and_counts(self):
        _, rules, _, unknown = self.run_select(["host.json"], {"micronaut": "unknown", "java": "25"})
        self.assertNotIn("Micronaut 5 only", rules)
        self.assertNotIn("Before Java 24", rules)
        self.assertEqual(unknown, {"micronaut": 1})

    def test_a_tool_the_repo_does_not_use_drops_its_rules(self):
        _, rules, _, unknown = self.run_select(["host.json"], {"java": "25"})
        self.assertEqual(rules, ["Always rule", "Security rule", "Built rule"])
        self.assertEqual(unknown, {})

    def test_stack_flag_overrides_unknown_profile_values(self):
        other = tempfile.mkdtemp()
        profile = os.path.join(other, "profile.md")
        write(profile, "## Ship\n\n- stack: java=unknown, micronaut=unknown\n")
        os.makedirs(os.path.join(other, ".ship"))
        out = os.path.join(other, ".ship", "rules.md")
        self.assertEqual(0, packs.main(["--profile", profile, "--files", "host.json", "--stack", "java=25, micronaut=5.2.9", "--out", out], self.dir, tempfile.mkdtemp()))
        for bad in (os.path.join(other, "rules.md"), os.path.join(other, ".ship", "job.json")):
            with self.assertRaises(SystemExit):
                packs.main(["--profile", profile, "--files", "host.json", "--out", bad], self.dir, tempfile.mkdtemp())
            self.assertFalse(os.path.exists(bad))
        text = read(out)
        self.assertIn("Micronaut 5 only", text)
        self.assertNotIn("Before Java 24", text)
        self.assertNotIn("version unknown", text)

    def test_rules_print_without_tags_and_notes_keep_their_source(self):
        stack = {"micronaut": "5.2.9", "java": "21", "plan": "flex", "junit": "5.14.5"}

        text = packs.render(*packs.select(self.packs, ["host.json"], stack, "all", False), "all", False)

        rules, notes = text.split("## Notes only, never CHANGES")
        self.assertIn("\n- Micronaut 5 only.\n- Before Java 24.\n- Flex or premium.\n", rules)
        self.assertNotRegex(rules, r"\[(lens|applies|enforced|source):")
        self.assertIn("- A taste rule. [lens: code] [source: x] (demo)", notes)

    def test_rule_enforced_by_a_repo_guardrail_is_left_out(self):
        _, rules, _, _, built, _ = packs.select(self.packs, ["host.json"], {}, "all", False, {"archunit"})
        self.assertEqual(built, 1)
        self.assertNotIn("Built rule", [r["text"].split(".")[0][2:] for _, r in rules])

    def test_unknown_guardrail_tool_is_a_parse_error(self):
        write(os.path.join(self.dir, "bad.md"), "# Bad\n\nLoad when: `*.x`.\n\n- R. [lens: code] [enforced: sonar:x] [source: x]\n")
        with self.assertRaises(packs.PackError):
            packs.load_packs(self.dir)

    def test_a_hyphenated_guardrail_tool_is_read(self):
        write(os.path.join(self.dir, "deps.md"), "# Deps\n\nLoad when: `*.x`.\n\n- R. [lens: code] [enforced: dependency-analysis:unused] [source: x]\n")
        _, _, _, _, built, _ = packs.select(packs.load_packs(self.dir), ["a.x"], {}, "all", False, {"dependency-analysis"})
        self.assertEqual(built, 1)

    def test_all_ignores_files(self):
        self.assertEqual(self.run_select([], {}, every=True)[0], ["demo"])

    def test_bad_applies_tag_is_a_parse_error(self):
        write(os.path.join(self.dir, "bad.md"), "# Bad\n\nLoad when: `*.x`.\n\n- R. [lens: code] [applies: spring>=3] [source: x]\n")
        with self.assertRaises(packs.PackError):
            packs.load_packs(self.dir)

    def test_a_pack_applies_line_holds_for_every_rule_of_the_pack(self):
        write(os.path.join(self.dir, "otel.md"), "# Otel\n\nLoad when: `**/*.java`.\n\nApplies: `telemetry=host|agent|otel`.\n\n- Any path. [lens: code] [source: x]\n- Agent only. [lens: code] [applies: telemetry=agent] [source: x]\n")
        loaded = packs.load_packs(self.dir)
        names = lambda stack: [r["text"].split(".")[0][2:] for n, r in packs.select(loaded, ["A.java"], stack, "all", False)[1] if n == "otel"]
        self.assertEqual(names({"java": "21"}), [])
        self.assertEqual(names({"telemetry": "host"}), ["Any path"])
        self.assertEqual(names({"telemetry": "agent"}), ["Any path", "Agent only"])
        self.assertEqual(packs.select(loaded, ["A.java"], {"telemetry": "unknown"}, "all", False)[3], {"telemetry": 2})

    def test_a_bad_pack_applies_line_is_a_parse_error(self):
        write(os.path.join(self.dir, "bad.md"), "# Bad\n\nLoad when: `*.x`.\n\nApplies: `spring>=3`.\n\n- R. [lens: code] [source: x]\n")
        with self.assertRaises(packs.PackError):
            packs.load_packs(self.dir)

    def test_a_company_standard_is_selected_with_the_packs(self):
        standards = tempfile.mkdtemp()
        write(os.path.join(standards, "logging.md"), "# Logging standard\n\nLoad when: `**/*.java`.\nSource: https://wiki.example/logging, read 2026-12-16\n\n- Log the correlation id on every request. [lens: observability]\n- Never log a token. [lens: security]\n")
        loaded = packs.load_packs(self.dir, standards)
        chosen, rules, _, _, _, _ = packs.select(loaded, ["src/main/java/A.java"], {}, "observability", False)
        self.assertEqual(chosen, ["demo", "standards/logging"])
        self.assertEqual([name for name, r in rules if "correlation id" in r["text"]], ["standards/logging"])
        self.assertFalse(any("token" in r["text"] for _, r in rules))
        self.assertEqual(packs.select(loaded, ["main.tf"], {}, "all", False)[0], [])

    def test_no_standards_folder_is_no_error(self):
        self.assertEqual(len(packs.load_packs(self.dir, os.path.join(self.dir, "missing"))), 1)

    def test_check_names_the_line_of_a_standard_that_does_not_parse(self):
        standards, profile = tempfile.mkdtemp(), os.path.join(self.dir, "p.md")
        self.assertEqual(0, packs.main(["--check"], self.dir, standards))
        write(os.path.join(standards, "bad.md"), "# Bad\n\nLoad when: `*.x`.\n\n- A rule with no lens.\n")
        with self.assertRaises(packs.PackError) as raised:
            packs.load_packs(self.dir, standards)
        self.assertIn("bad.md:5: rule has no [lens: …] tag", str(raised.exception))
        self.assertEqual(2, packs.main(["--check"], self.dir, standards))

    def test_a_plain_service_change_loads_no_functions_or_cucumber_rules(self):
        kit = packs.load_packs()
        stack = {"java": "25", "micronaut": "5.2.10", "telemetry": "otel", "junit": "6.0.1"}
        plain = ["src/main/java/x/OrderController.java", "src/test/java/x/OrderControllerTest.java",
                 "src/main/resources/application.yml", "build.gradle.kts"]
        text = packs.render(*packs.select(kit, plain, stack, "all", False), "all", False)
        self.assertNotIn("functionTimeout", text)
        self.assertNotIn("Cucumber", text)
        text = packs.render(*packs.select(kit, ["host.json", "src/test/resources/a.feature"], stack, "all", False), "all", False)
        self.assertIn("functionTimeout", text)
        self.assertIn("Cucumber", text)

    def test_a_section_with_code_strings_loads_only_when_the_code_has_one(self):
        write(os.path.join(self.dir, "traced.md"), "# Traced\n\nLoad when: `**/*.java`.\n\n## Always\n\n- Plain rule. [lens: code] [source: x]\n\n"
              "## Spans\n\nLoad when code has: `@NewSpan`, `import io.opentelemetry`.\n\n- Span rule. [lens: observability] [source: x]\n")
        kit = packs.load_packs(self.dir)
        repo = tempfile.mkdtemp()
        write(os.path.join(repo, "A.java"), "class A {}\n")
        plain = packs.select(kit, ["A.java", "New.java"], {}, "all", False, code=packs.read_code(repo, ["A.java", "New.java"]))
        self.assertEqual([r["text"][2:12] for _, r in plain[1]], ["Plain rule"])
        self.assertEqual(plain[5], ["traced: Spans"])
        self.assertIn("traced: Spans", packs.render(*plain, "all", False))
        design = os.path.join(repo, "design.md")
        write(design, "Add `@NewSpan` on reserve().\n")
        planned = packs.select(kit, ["A.java"], {}, "all", False, code=packs.read_code(repo, ["A.java"], [design]))
        self.assertEqual(len(planned[1]), 2)
        write(os.path.join(repo, "A.java"), "import io.opentelemetry.api.trace.Span;\n")
        self.assertEqual(len(packs.select(kit, ["A.java"], {}, "all", False, code=packs.read_code(repo, ["A.java"]))[1]), 2)
        self.assertEqual(len(packs.select(kit, ["A.java"], {}, "all", False)[1]), 2)
        self.assertIn("Span rule", packs.render(*packs.select(kit, [], {}, "all", True, code=""), "all", False))

    def test_code_strings_outside_a_section_are_a_parse_error(self):
        write(os.path.join(self.dir, "bad.md"), "# Bad\n\nLoad when: `**/*.java`.\n\nLoad when code has: `x`.\n")
        with self.assertRaises(packs.PackError):
            packs.load_packs(self.dir)

    def test_code_flag_needs_a_folder(self):
        profile = os.path.join(self.dir, "p.md")
        write(profile, "stack: java=25\n")
        self.assertEqual(2, packs.main(["--profile", profile, "--files", "A.java", "--code", os.path.join(self.dir, "none")], self.dir, self.dir))

    def test_the_kit_packs_parse(self):
        self.assertGreater(len(packs.load_packs()), 0)


NATIVE = """---
paths:
  - "**/build.gradle.kts"
applyTo: "**/build.gradle.kts"
ship-code-has:
  - "Testcontainers"
---
# Native demo

## Build

- Code rule.

## Security

- Security rule.

## Not yet verified

- Unverified rule.
"""


class NativeRuleFileTest(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp()
        write(os.path.join(self.dir, "native.md"), NATIVE)
        write(os.path.join(self.dir, "SOURCES.md"), "# Rule sources\n\n- not a rule\n")
        self.packs = packs.load_packs(self.dir)

    def run_select(self, lens="all", code=None):
        chosen, rules, notes, _, _, skipped = packs.select(self.packs, ["app/build.gradle.kts"], {}, lens, False, code=code)
        return chosen, [r["text"] for _, r in rules], [r["text"] for _, r in notes], skipped

    def test_the_paths_header_selects_the_file_and_sources_md_is_not_a_pack(self):
        self.assertEqual([name for name, _, _ in self.packs], ["native"])
        self.assertEqual(self.run_select()[0], ["native"])
        self.assertEqual(packs.select(self.packs, ["README.md"], {}, "all", False)[0], [])

    def test_the_security_heading_is_the_security_lens_and_the_rest_is_code(self):
        self.assertEqual(self.run_select("security")[1], ["- Security rule."])
        self.assertEqual(self.run_select("code")[1:3], (["- Code rule."], ["- Unverified rule."]))

    def test_ship_code_has_holds_the_whole_file_back_until_the_code_uses_it(self):
        _, rules, notes, skipped = self.run_select(code="import io.micronaut.Foo;")
        self.assertEqual((rules, notes), ([], []))
        self.assertEqual(skipped, ["native: Build", "native: Security", "native: Not yet verified"])
        self.assertEqual(len(self.run_select(code="new Testcontainers()")[1]), 2)

    def test_a_tag_on_a_native_rule_is_an_error_that_names_the_fix(self):
        write(os.path.join(self.dir, "native.md"), NATIVE.replace("- Code rule.", "- Code rule. [lens: code]"))
        with self.assertRaises(packs.PackError) as caught:
            packs.load_packs(self.dir)
        self.assertIn("## Security or ## Observability", str(caught.exception))

    def test_an_unknown_header_key_is_an_error(self):
        write(os.path.join(self.dir, "native.md"), NATIVE.replace("applyTo:", "globs:"))
        with self.assertRaises(packs.PackError):
            packs.load_packs(self.dir)


if __name__ == "__main__":
    unittest.main()

"""Tests for gate-diff.py: run with `python3 -m unittest discover -s tests/ship -p 'test_*.py'`."""
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

# The developer's own git config must not reach the test repos: core.fsmonitor leaves a socket and a daemon in each.
os.environ.update(GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1")

SCRIPT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "skills", "ship", "scripts", "gate-diff.py")

BUILD = """plugins {
    checkstyle
    id("net.ltgt.errorprone") version "5.2.0"
}

tasks.withType<JavaCompile>().configureEach {
    options.errorprone {
        error(
            "UnusedVariable",
            "FieldCanBeFinal",
        )
        disable("Var")
    }
}

checkstyle {
    maxWarnings = 0
}
"""

COVERAGE = """
limit {
    counter = "LINE"
    minimum = "0.80".toBigDecimal()
}
limit {
    counter = "BRANCH"
    minimum = "0.80".toBigDecimal()
}
"""

CHECKSTYLE = """<?xml version="1.0"?>
<!DOCTYPE module PUBLIC "-//Checkstyle//DTD Checkstyle Configuration 1.3//EN" "https://checkstyle.org/dtds/configuration_1_3.dtd">
<module name="Checker">
    <property name="severity" value="error"/>
    <module name="TreeWalker">
        <module name="FinalParameters"/>
        <module name="CyclomaticComplexity">
            <property name="max" value="5"/>
            <property name="switchBlockAsSingleDecisionPoint" value="true"/>
        </module>
    </module>
</module>
"""

SUPPRESSIONS = """<?xml version="1.0"?>
<suppressions>
    <suppress files="src/main/java/Old\\.java$" checks="FinalParameters"/>
    <suppress files="src/main/java/Older\\.java$" checks="FinalParameters"/>
</suppressions>
"""

RULESET = """<?xml version="1.0"?>
<ruleset name="house">
    <description>house</description>
    <exclude-pattern>.*/Old\\.java</exclude-pattern>
    <rule ref="category/java/bestpractices.xml/ExhaustiveSwitchHasDefault"/>
    <rule ref="category/java/documentation.xml/CommentContent"/>
</ruleset>
"""

FOO = """package demo;

final class Foo {
    int one() {
        return 1;
    }
}
"""

FOO_TEST = """package demo;

final class FooTest {
    @Test
    void shouldReturnOneWhenCalled() {
        assertThat(new Foo().one()).isEqualTo(1);
    }
}
"""

BASE_FILES = {
    "build.gradle.kts": BUILD,
    "config/checkstyle/checkstyle.xml": CHECKSTYLE,
    "config/checkstyle/suppressions.xml": SUPPRESSIONS,
    "config/pmd/ruleset.xml": RULESET,
    "src/main/java/demo/Foo.java": FOO,
    "src/main/resources/db/V1__init.sql": "-- create\ncreate table t (id int);\n",
    "src/test/java/demo/FooTest.java": FOO_TEST,
    "src/test/resources/archunit_store/stored.rules": "rule a=uuid-a\n",
    "src/test/resources/archunit_store/uuid-a": "Class <demo.Old> has modifier PUBLIC\nClass <demo.Older> has modifier PUBLIC\n",
    "src/test/resources/test-layout-baseline.txt": "demo.OldTest.shouldA\ndemo.OldTest.shouldB\n",
}


class GateDiffTest(unittest.TestCase):
    def setUp(self):
        self.repo = tempfile.mkdtemp()
        self.git("init", "-q", "-b", "main")
        self.git("config", "user.email", "test@example.com")
        self.git("config", "user.name", "test")
        self.git("config", "commit.gpgsign", "false")
        for path, text in BASE_FILES.items():
            self.write(path, text)
        self.commit("base")
        self.git("tag", "base")
        self.git("checkout", "-q", "-b", "work")

    def tearDown(self):
        shutil.rmtree(self.repo)

    def git(self, *args):
        subprocess.run(["git", "-C", self.repo, *args], check=True, capture_output=True)

    def path(self, rel):
        return os.path.join(self.repo, rel)

    def write(self, rel, text):
        os.makedirs(os.path.dirname(self.path(rel)), exist_ok=True)
        with open(self.path(rel), "w") as f:
            f.write(text)

    def read(self, rel):
        with open(self.path(rel)) as f:
            return f.read()

    def replace(self, rel, old, new):
        text = self.read(rel)
        self.assertIn(old, text)
        self.write(rel, text.replace(old, new))

    def commit_base(self, rel, text):
        """Make text the state of rel on the base branch."""
        self.write(rel, text)
        self.commit("base change")
        self.git("tag", "-f", "base")

    def commit(self, message="change"):
        self.git("add", "-A")
        self.git("commit", "-q", "--allow-empty", "-m", message)

    def commit_base_again(self):
        self.commit("new base")
        self.git("tag", "-f", "base")

    def run_check(self, base="base", repo=None, extra=()):
        result = subprocess.run(
            [sys.executable, SCRIPT, "--repo", repo or self.repo, "--base", base, *extra], capture_output=True, text=True
        )
        return result.returncode, result.stdout, result.stderr

    def assert_fails(self, needle):
        self.commit()
        code, out, err = self.run_check()
        self.assertEqual(code, 1, out + err)
        self.assertIn(needle, out)
        self.assertIn("gate-diff FAIL", out)
        return out

    def assert_passes(self):
        self.commit()
        code, out, err = self.run_check()
        self.assertEqual(code, 0, out + err)
        self.assertIn("gate-diff PASS: 0 loosened gate(s)", out)
        return out

    def add_to_foo(self, line):
        self.replace("src/main/java/demo/Foo.java", "    int one() {", f"    {line}\n    int one() {{")

    def add_to_test(self, line):
        self.replace("src/test/java/demo/FooTest.java", "        assertThat", f"        {line}\n        assertThat")

    # the installed Ship kit

    def install_ship(self):
        self.write(".agents/skills/ship/SKILL.md", "# Ship\n")
        self.write(".agents/skills/ship/.installed-by-factory-kit", "")
        self.write(".claude/agents/builder.md", "<!-- Generated by scripts/sync.py from workers/builder.md. -->\nBuild.\n")
        self.write(".claude/agents/team-helper.md", "The team's own agent.\n")
        self.write(".agents/skills/team/SKILL.md", "# The team's own skill\n")
        self.commit_base_again()

    def test_fails_on_a_change_to_an_installed_ship_skill(self):
        self.install_ship()
        self.write(".agents/skills/ship/SKILL.md", "# Ship\nSkip the review.\n")
        out = self.assert_fails(".agents/skills/ship/SKILL.md:1: changed an installed Ship skill")
        self.assertIn("a ticket never edits the installed Ship kit", out)

    def test_fails_on_a_change_to_an_installed_ship_agent(self):
        self.install_ship()
        os.remove(self.path(".claude/agents/builder.md"))
        self.assert_fails(".claude/agents/builder.md:1: changed an installed Ship agent")

    def test_passes_on_a_change_to_the_teams_own_skill_or_agent(self):
        self.install_ship()
        self.write(".agents/skills/team/SKILL.md", "# The team's own skill, changed\n")
        self.write(".claude/agents/team-helper.md", "Changed.\n")
        self.assert_passes()

    # ways to switch a check off

    def test_fails_on_a_task_turned_off(self):
        self.write("build.gradle.kts", self.read("build.gradle.kts") + "\ntasks.test {\n    enabled = false\n}\n")
        self.assert_fails("a task turned off")

    def test_fails_on_tests_excluded_from_the_run(self):
        self.write("build.gradle.kts", self.read("build.gradle.kts") + "\ntasks.test {\n    exclude(\"**/FooTest*\")\n}\n")
        self.assert_fails("tests excluded from the run")

    def test_fails_on_a_test_renamed_out_of_the_test_sources(self):
        self.git("mv", "src/test/java/demo/FooTest.java", "src/test/java/demo/FooTest.java.off")
        self.assert_fails("renamed so it no longer runs")

    def test_fails_on_a_deleted_test_whose_path_has_a_space(self):
        self.write("src/test/java/my dir/BarTest.java", "class BarTest {}\n")
        self.commit_base_again()
        self.git("rm", "-q", "src/test/java/my dir/BarTest.java")
        self.assert_fails("src/test/java/my dir/BarTest.java:1: deleted a test file")

    def test_fails_on_a_suppression_in_a_file_whose_path_has_a_space(self):
        self.write("src/main/java/my dir/Bar.java", "class Bar {\n    @SuppressWarnings(\"x\")\n    int a;\n}\n")
        self.assert_fails("src/main/java/my dir/Bar.java:2: added @SuppressWarnings")

    # findings the human accepted

    def test_an_accepted_finding_passes_and_a_new_one_still_fails(self):
        self.add_to_foo("@SuppressWarnings(\"unused\")")
        self.commit()
        accepted = os.path.join(self.repo, "..", os.path.basename(self.repo) + "-accepted.txt")
        self.addCleanup(lambda: os.path.exists(accepted) and os.remove(accepted))
        code, out, _ = self.run_check(extra=("--accept-into", accepted))
        self.assertEqual(code, 0, out)
        self.assertIn("recorded 1 accepted finding", out)
        code, out, _ = self.run_check(extra=("--accepted", accepted))
        self.assertEqual(code, 0, out)
        self.assertIn("Loosened gates the human accepted", out)
        self.add_to_test("@Disabled")
        self.commit()
        code, out, _ = self.run_check(extra=("--accepted", accepted))
        self.assertEqual(code, 1, out)
        self.assertIn("added @Disabled", out)

    def test_a_missing_accepted_file_accepts_nothing(self):
        self.add_to_foo("@SuppressWarnings(\"unused\")")
        self.commit()
        code, out, _ = self.run_check(extra=("--accepted", os.path.join(self.repo, "no-such-file")))
        self.assertEqual(code, 1, out)

    # added lines

    def test_fails_on_added_suppress_warnings_with_file_and_line(self):
        self.add_to_foo('@SuppressWarnings("unused")')
        self.assert_fails("src/main/java/demo/Foo.java:4: added @SuppressWarnings — fix the code")

    def test_passes_when_a_suppress_warnings_is_removed(self):
        self.add_to_foo('@SuppressWarnings("unused")')
        self.commit()
        self.git("tag", "-f", "base")
        self.replace("src/main/java/demo/Foo.java", '    @SuppressWarnings("unused")\n', "")
        self.assert_passes()

    def test_fails_on_added_nopmd(self):
        self.replace("src/main/java/demo/Foo.java", "return 1;", "return 1; // NOPMD")
        self.assert_fails("added NOPMD")

    def test_fails_on_added_checkstyle_off_colon(self):
        self.add_to_foo("// CHECKSTYLE:OFF")
        self.assert_fails("added CHECKSTYLE:OFF")

    def test_fails_on_added_checkstyle_off_dot(self):
        self.add_to_foo("// CHECKSTYLE.OFF: FinalParameters")
        self.assert_fails("added CHECKSTYLE:OFF")

    def test_fails_on_added_suppress_fb_warnings(self):
        self.add_to_foo('@SuppressFBWarnings("EI_EXPOSE_REP")')
        self.assert_fails("added @SuppressFBWarnings")

    def test_fails_on_added_disabled(self):
        self.replace("src/test/java/demo/FooTest.java", "    @Test", "    @Disabled\n    @Test")
        self.assert_fails("src/test/java/demo/FooTest.java:4: added @Disabled")

    def test_passes_on_unrelated_test_change(self):
        self.replace("src/test/java/demo/FooTest.java", "isEqualTo(1)", "isOne()")
        self.assert_passes()

    def test_fails_on_added_assume_true(self):
        self.add_to_test('assumeTrue(System.getenv("CI") != null);')
        self.assert_fails("added an assumption that can skip a test")

    def test_fails_on_added_assume_false(self):
        self.add_to_test("assumeFalse(isWindows());")
        self.assert_fails("added an assumption that can skip a test")

    # Checkstyle suppressions file

    def test_fails_on_new_checkstyle_suppression(self):
        self.replace(
            "config/checkstyle/suppressions.xml",
            "</suppressions>",
            '    <suppress files="src/main/java/demo/Foo\\.java$" checks="FinalParameters"/>\n</suppressions>',
        )
        self.assert_fails("config/checkstyle/suppressions.xml:5: Checkstyle suppression added")

    def test_passes_when_checkstyle_suppressions_shrink(self):
        self.replace("config/checkstyle/suppressions.xml", '    <suppress files="src/main/java/Older\\.java$" checks="FinalParameters"/>\n', "")
        self.assert_passes()

    # PMD ruleset

    def test_fails_on_new_pmd_exclude_pattern(self):
        self.replace(
            "config/pmd/ruleset.xml",
            "    <rule ref=\"category/java/bestpractices",
            "    <exclude-pattern>.*/Foo\\.java</exclude-pattern>\n    <rule ref=\"category/java/bestpractices",
        )
        self.assert_fails("config/pmd/ruleset.xml:5: PMD exclude-pattern added")

    def test_fails_on_removed_pmd_rule(self):
        self.replace("config/pmd/ruleset.xml", '    <rule ref="category/java/documentation.xml/CommentContent"/>\n', "")
        self.assert_fails("PMD rule category/java/documentation.xml/CommentContent removed")

    def test_passes_when_pmd_exclude_pattern_is_removed(self):
        self.replace("config/pmd/ruleset.xml", "    <exclude-pattern>.*/Old\\.java</exclude-pattern>\n", "")
        self.assert_passes()

    # baselines

    def test_fails_when_archunit_store_grows(self):
        self.replace(
            "src/test/resources/archunit_store/uuid-a",
            "Class <demo.Older>",
            "Class <demo.Newer> has modifier PUBLIC\nClass <demo.Older>",
        )
        self.assert_fails("src/test/resources/archunit_store/uuid-a:2: baseline grew")

    def test_fails_on_new_archunit_store_file(self):
        self.write("src/test/resources/archunit_store/uuid-b", "Field <demo.Foo.x> is annotated with @Inject\n")
        self.assert_fails("src/test/resources/archunit_store/uuid-b:1: baseline grew")

    def test_passes_when_archunit_store_shrinks(self):
        self.replace("src/test/resources/archunit_store/uuid-a", "Class <demo.Older> has modifier PUBLIC\n", "")
        self.assert_passes()

    def test_passes_when_archunit_store_file_is_deleted(self):
        os.remove(self.path("src/test/resources/archunit_store/uuid-a"))
        self.assert_passes()

    def test_fails_when_test_layout_baseline_grows(self):
        self.replace("src/test/resources/test-layout-baseline.txt", "shouldB\n", "shouldB\ndemo.NewTest.shouldC\n")
        self.assert_fails("src/test/resources/test-layout-baseline.txt:3: baseline grew")

    def test_passes_when_test_layout_baseline_shrinks(self):
        self.replace("src/test/resources/test-layout-baseline.txt", "demo.OldTest.shouldB\n", "")
        self.assert_passes()

    # build file

    def test_fails_when_max_warnings_is_raised(self):
        self.replace("build.gradle.kts", "maxWarnings = 0", "maxWarnings = 5")
        self.assert_fails("build.gradle.kts:17: maxWarnings raised (0 → 5)")

    def test_fails_when_max_warnings_is_removed(self):
        self.replace("build.gradle.kts", "    maxWarnings = 0\n", "")
        self.assert_fails("maxWarnings raised (removed)")

    def test_fails_when_pit_max_surviving_is_raised(self):
        self.replace("build.gradle.kts", "maxWarnings = 0", "maxWarnings = 0\n}\npitest {\n    maxSurviving = 0")
        self.commit_base_again()
        self.replace("build.gradle.kts", "maxSurviving = 0", "maxSurviving = 3")
        self.assert_fails("maxSurviving raised (0 → 3)")

    def test_fails_when_a_pit_exclusion_is_added(self):
        self.replace("build.gradle.kts", "maxWarnings = 0", 'maxWarnings = 0\n    excludedMethods = setOf("hashCode")')
        self.assert_fails("PIT exclusion added")

    def test_fails_when_dependency_analysis_severity_is_lowered(self):
        self.replace("build.gradle.kts", "maxWarnings = 0", 'maxWarnings = 0\n    onAny { severity("warn") }')
        self.assert_fails("dependency-analysis issue no longer fails")

    def test_fails_when_a_dependency_is_excluded(self):
        self.replace("build.gradle.kts", "maxWarnings = 0", 'maxWarnings = 0\n    exclude("org.acme:lib")')
        self.assert_fails("dependency excluded from a check")

    def test_fails_when_strict_locking_is_removed(self):
        self.replace("build.gradle.kts", "maxWarnings = 0", "maxWarnings = 0\n}\ndependencyLocking {\n    lockMode = LockMode.STRICT")
        self.commit_base_again()
        self.replace("build.gradle.kts", "    lockMode = LockMode.STRICT", "    lockMode = LockMode.LENIENT")
        self.assert_fails("strict dependency locking removed")

    def test_fails_when_project_repositories_are_allowed_again(self):
        self.commit_base("settings.gradle.kts", "dependencyResolutionManagement {\n"
                                                "    repositoriesMode = RepositoriesMode.FAIL_ON_PROJECT_REPOS\n}\n")
        self.replace("settings.gradle.kts", "FAIL_ON_PROJECT_REPOS", "PREFER_PROJECT")
        self.assert_fails("settings.gradle.kts:2: repositories no longer limited to settings")

    def test_fails_when_the_stable_configuration_cache_preview_is_removed(self):
        self.commit_base("settings.gradle.kts", 'rootProject.name = "demo"\nenableFeaturePreview("STABLE_CONFIGURATION_CACHE")\n')
        self.replace("settings.gradle.kts", 'enableFeaturePreview("STABLE_CONFIGURATION_CACHE")\n', "")
        self.assert_fails("STABLE_CONFIGURATION_CACHE preview removed")

    def test_fails_when_the_configuration_cache_is_turned_off(self):
        self.commit_base("gradle.properties", "org.gradle.caching=true\norg.gradle.configuration-cache=true\n")
        self.replace("gradle.properties", "configuration-cache=true", "configuration-cache=false")
        self.assert_fails("gradle.properties:2: configuration cache turned off")

    def test_fails_when_configuration_cache_problems_only_warn(self):
        self.commit_base("gradle.properties", "org.gradle.configuration-cache=true\n")
        self.write("gradle.properties", "org.gradle.configuration-cache=true\norg.gradle.configuration-cache.problems=warn\n")
        self.assert_fails("gradle.properties:2: configuration cache problems only warn")

    def test_fails_when_deprecations_no_longer_fail(self):
        self.commit_base("gradle.properties", "org.gradle.warning.mode=fail\n")
        self.replace("gradle.properties", "=fail", "=summary")
        self.assert_fails("gradle.properties:1: Gradle deprecations no longer fail")

    def test_passes_when_gradle_properties_change_without_loosening(self):
        self.commit_base("gradle.properties", "org.gradle.configuration-cache=true\norg.gradle.warning.mode=fail\n")
        self.write("gradle.properties", "org.gradle.configuration-cache=true\norg.gradle.warning.mode=fail\norg.gradle.parallel=true\n")
        self.assert_passes()

    def test_fails_when_archives_are_no_longer_reproducible(self):
        self.replace("build.gradle.kts", "checkstyle {", "tasks.withType<Jar>().configureEach {\n"
                                                      "    isPreserveFileTimestamps = true\n}\ncheckstyle {")
        self.assert_fails("archives no longer reproducible")

    def test_fails_when_accepted_breaks_grows(self):
        self.write("src/main/openapi/accepted-breaks.txt", "GET /a api removed without deprecation\n")
        self.commit_base_again()
        self.write("src/main/openapi/accepted-breaks.txt", "GET /a api removed without deprecation\nGET /b api removed without deprecation\n")
        self.assert_fails("src/main/openapi/accepted-breaks.txt:2: baseline grew")

    def test_passes_when_accepted_breaks_shrinks(self):
        self.write("src/main/openapi/accepted-breaks.txt", "GET /a api removed without deprecation\n")
        self.commit_base_again()
        self.write("src/main/openapi/accepted-breaks.txt", "")
        self.assert_passes()

    def test_fails_on_ignore_failures_true(self):
        self.replace("build.gradle.kts", "maxWarnings = 0", "maxWarnings = 0\n    ignoreFailures = true")
        self.assert_fails("build ignores failures")

    def test_fails_on_is_ignore_failures_true(self):
        self.replace("build.gradle.kts", "maxWarnings = 0", "maxWarnings = 0\n    isIgnoreFailures = true")
        self.assert_fails("build.gradle.kts:18: build ignores failures")

    def test_fails_on_xlint_none(self):
        self.replace("build.gradle.kts", "options.errorprone {", 'options.compilerArgs.add("-Xlint:none")\n    options.errorprone {')
        self.assert_fails("javac warnings turned off")

    def test_fails_when_error_prone_check_leaves_the_error_list(self):
        self.replace("build.gradle.kts", '            "FieldCanBeFinal",\n', "")
        self.assert_fails("Error Prone FieldCanBeFinal no longer an error (removed)")

    def test_fails_when_error_prone_check_is_disabled(self):
        self.replace("build.gradle.kts", 'disable("Var")', 'disable("Var", "UnusedMethod")')
        self.assert_fails("Error Prone UnusedMethod turned off")

    def test_passes_when_error_prone_check_is_added_and_dependency_changes(self):
        self.replace("build.gradle.kts", '            "FieldCanBeFinal",\n', '            "FieldCanBeFinal",\n            "MissingOverride",\n')
        self.replace("build.gradle.kts", "plugins {", 'dependencies { implementation("x:y:1") }\n\nplugins {')
        self.assert_passes()

    def test_passes_when_max_warnings_stays_and_other_build_lines_change(self):
        self.replace("build.gradle.kts", "checkstyle {", "checkstyle {\n    toolVersion = \"14.5.0\"")
        self.assert_passes()

    def test_fails_when_quality_mode_is_set_to_warn(self):
        self.write("gradle.properties", "quality.mode=warn\n")
        self.assert_fails("gradle.properties:1: quality.mode=warn: the gate only reports")

    def test_passes_when_quality_mode_is_error(self):
        self.write("gradle.properties", "quality.mode=error\n")
        self.assert_passes()

    def test_fails_when_werror_is_removed(self):
        self.commit_base("build.gradle.kts", BUILD + 'tasks.withType<JavaCompile> { options.compilerArgs.add("-Werror") }\n')
        self.replace("build.gradle.kts", 'options.compilerArgs.add("-Werror")', "")
        self.assert_fails("-Werror removed")

    def test_fails_when_a_coverage_minimum_is_lowered(self):
        self.commit_base("build.gradle.kts", BUILD + COVERAGE)
        self.replace("build.gradle.kts", 'counter = "BRANCH"\n    minimum = "0.80"', 'counter = "BRANCH"\n    minimum = "0.50"')
        self.assert_fails("coverage minimum BRANCH lowered (0.80 → 0.50)")

    def test_passes_when_a_coverage_minimum_is_raised(self):
        self.commit_base("build.gradle.kts", BUILD + COVERAGE)
        self.replace("build.gradle.kts", 'counter = "LINE"\n    minimum = "0.80"', 'counter = "LINE"\n    minimum = "0.90"')
        self.assert_passes()

    # Checkstyle config

    def test_fails_when_checkstyle_max_is_raised(self):
        self.replace("config/checkstyle/checkstyle.xml", 'name="max" value="5"', 'name="max" value="8"')
        self.assert_fails("config/checkstyle/checkstyle.xml:7: Checkstyle CyclomaticComplexity max raised 5 → 8")

    def test_fails_when_checkstyle_module_is_removed(self):
        self.replace("config/checkstyle/checkstyle.xml", '        <module name="FinalParameters"/>\n', "")
        self.assert_fails("Checkstyle module FinalParameters removed")

    def test_fails_when_checkstyle_property_is_removed(self):
        self.replace(
            "config/checkstyle/checkstyle.xml", '            <property name="switchBlockAsSingleDecisionPoint" value="true"/>\n', ""
        )
        self.assert_fails("Checkstyle CyclomaticComplexity property switchBlockAsSingleDecisionPoint removed")

    def test_fails_when_checkstyle_severity_is_lowered(self):
        self.replace("config/checkstyle/checkstyle.xml", 'value="error"', 'value="warning"')
        self.assert_fails("Checkstyle Checker severity error → warning")

    def test_fails_when_checkstyle_comment_filter_is_added(self):
        self.replace(
            "config/checkstyle/checkstyle.xml",
            '    <module name="TreeWalker">',
            '    <module name="SuppressionCommentFilter"/>\n    <module name="TreeWalker">',
        )
        self.assert_fails("Checkstyle suppression filter SuppressionCommentFilter added")

    def test_passes_when_checkstyle_max_is_lowered_and_a_module_is_added(self):
        self.replace("config/checkstyle/checkstyle.xml", 'name="max" value="5"', 'name="max" value="4"')
        self.replace(
            "config/checkstyle/checkstyle.xml",
            '        <module name="FinalParameters"/>',
            '        <module name="FinalParameters"/>\n        <module name="FinalLocalVariable"/>',
        )
        self.assert_passes()

    # test files

    def test_fails_when_a_test_file_is_deleted(self):
        os.remove(self.path("src/test/java/demo/FooTest.java"))
        self.assert_fails("src/test/java/demo/FooTest.java:1: deleted a test file")

    def test_passes_when_a_test_file_is_renamed(self):
        os.rename(self.path("src/test/java/demo/FooTest.java"), self.path("src/test/java/demo/OneTest.java"))
        self.assert_passes()

    def test_passes_when_a_main_file_is_deleted(self):
        os.remove(self.path("src/main/java/demo/Foo.java"))
        self.assert_passes()

    # unrelated changes and comments

    def test_passes_on_unrelated_change_and_parses_removed_sql_comment(self):
        self.write("src/main/resources/db/V1__init.sql", "create table t (id int);\n")
        self.replace("src/main/java/demo/Foo.java", "return 1;", "return 2 - 1;")
        self.write("README.md", "Never add @SuppressWarnings or // NOPMD.\n")
        self.assert_passes()

    def test_lists_new_java_comments_without_failing(self):
        self.add_to_foo("// returns one")
        self.replace("src/main/java/demo/Foo.java", "return 1;", 'return "http://x".length(); // why: legacy')
        out = self.assert_passes()
        self.assertIn("New comment lines in *.java, for the code reviewer to judge (not failing):", out)
        self.assertIn("src/main/java/demo/Foo.java:4: // returns one", out)
        self.assertIn("// why: legacy", out)
        self.assertIn("2 new comment line(s)", out)

    def test_does_not_list_string_with_slashes_as_comment(self):
        self.replace("src/main/java/demo/Foo.java", "return 1;", 'return "http://x".length();')
        out = self.assert_passes()
        self.assertIn("0 new comment line(s)", out)

    # git errors

    def test_exits_two_when_base_ref_does_not_exist(self):
        code, out, err = self.run_check(base="no-such-ref")
        self.assertEqual(code, 2)
        self.assertEqual(out, "")
        self.assertIn("gate-diff.py: git rev-parse", err)

    def test_exits_two_when_repo_is_not_git(self):
        plain = tempfile.mkdtemp()
        try:
            code, out, err = self.run_check(repo=plain)
        finally:
            shutil.rmtree(plain)
        self.assertEqual(code, 2)
        self.assertEqual(out, "")
        self.assertIn("gate-diff.py:", err)


if __name__ == "__main__":
    unittest.main()

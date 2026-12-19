"""Tests for house-style.py: run with `python3 -m unittest discover -s tests/ship -p 'test_*.py'`."""
import importlib.util
import os
import shutil
import subprocess
import tempfile
import unittest

# The developer's own git config must not reach the test repos: core.fsmonitor leaves a socket and a daemon in each.
os.environ.update(GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1")

SCRIPT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "skills", "ship", "scripts", "house-style.py")
SPEC = importlib.util.spec_from_file_location("house_style", SCRIPT)
house_style = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(house_style)

ASSETS = os.path.join(os.path.dirname(SCRIPT), "..", "..", "java-guardrails", "assets")
TEST = "src/test/java/shop/OrderTest.java"
MAIN = "src/main/java/shop/Order.java"


class HouseStyleTest(unittest.TestCase):
    def setUp(self):
        self.repo = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.repo)
        self.git("init", "-q", "-b", "main")
        self.git("config", "user.email", "test@example.com")
        self.git("config", "user.name", "test")
        self.git("config", "commit.gpgsign", "false")
        # Code that predates the branch is not this branch's to fix.
        self.write(TEST, "import static org.junit.jupiter.api.Assertions.assertEquals;\nclass OrderTest {}\n")
        self.commit()
        self.git("checkout", "-q", "-b", "ticket")

    def git(self, *args):
        return subprocess.run(["git", "-C", self.repo, *args], capture_output=True, text=True, check=True).stdout

    def write(self, rel, text):
        path = os.path.join(self.repo, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "a") as f:
            f.write(text)

    def commit(self):
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "change")

    def run_check(self):
        proc = subprocess.run(["python3", SCRIPT, "--repo", self.repo, "--base", "main"], capture_output=True, text=True)
        return proc.returncode, proc.stdout

    def test_clean_assertj_and_text_blocks_pass(self):
        self.write(TEST, 'void totals() {\n  assertThat(order.total()).isEqualTo(5);\n'
                         '  assertThatThrownBy(() -> order.pay()).isInstanceOf(IllegalStateException.class);\n'
                         '  var body = """\n      {\n        "id": "o-1"\n      }\n      """;\n}\n')
        self.write(MAIN, 'class Order { String name = "say \\"hi\\""; }\n')
        self.commit()
        self.assertEqual(self.run_check(), (0, "house-style: clean\n"))

    def test_a_junit_or_hamcrest_assertion_in_a_test_fails(self):
        self.write(TEST, "import static org.hamcrest.MatcherAssert.assertThat;\n"
                         "void totals() { assertEquals(5, order.total()); }\n"
                         "void pays() { Assertions.assertThrows(IllegalStateException.class, order::pay); }\n")
        self.commit()
        code, out = self.run_check()
        self.assertEqual(code, 1)
        self.assertIn(f"{TEST}:3: JUnit or Hamcrest assertion imported — use AssertJ", out)
        self.assertIn(f"{TEST}:4: JUnit assertion — use AssertJ", out)
        self.assertIn(f"{TEST}:5: JUnit assertion — use AssertJ", out)
        self.assertIn("house-style: 3 finding(s)", out)

    def test_a_junit_call_outside_a_test_source_is_not_a_test_rule(self):
        self.write(MAIN, "class Order { void check() { assertTrue(ok); } }\n")
        self.commit()
        self.assertEqual(self.run_check()[0], 0)

    def test_json_in_an_escaped_string_fails_anywhere(self):
        self.write(TEST, 'String body = "{\\"id\\": \\"o-1\\"}";\n')
        self.write(MAIN, 'String json = "[{\\"sku\\":1}]";\nString line = "\\"total\\": " + total;\n')
        self.commit()
        code, out = self.run_check()
        self.assertEqual(code, 1)
        self.assertIn(f"{TEST}:3: JSON in an escaped one-line string — write the JSON as a text block", out)
        self.assertIn(f"{MAIN}:1: JSON in an escaped one-line string", out)
        self.assertIn(f"{MAIN}:2: JSON in an escaped one-line string", out)

    def test_a_comment_is_not_code(self):
        self.write(TEST, "// assertEquals(5, total) was the old style\n")
        self.commit()
        self.assertEqual(self.run_check()[0], 0)

    # Gradle build files

    def test_a_lazy_kotlin_build_passes(self):
        self.write("build.gradle.kts", 'plugins {\n    alias(libs.plugins.micronaut.application)\n}\n'
                                       'java { toolchain { languageVersion = JavaLanguageVersion.of(25) } }\n'
                                       'dependencies { implementation(libs.micronaut.http) }\n'
                                       'tasks.withType<JavaCompile>().configureEach { options.release = 25 }\n'
                                       'tasks.register<Copy>("copySpec") { from(layout.buildDirectory) }\n'
                                       'tasks.named<Test>("test") { useJUnitPlatform() }\n')
        self.write("settings.gradle.kts", 'plugins { id("org.gradle.toolchains.foojay-resolver-convention") version "1.0.0" }\n')
        self.write("gradle/libs.versions.toml", '[libraries]\nmicronaut-http = { module = "io.micronaut:micronaut-http" }\n')
        self.commit()
        self.assertEqual(self.run_check(), (0, "house-style: clean\n"))

    def test_the_java_guardrails_snippets_pass(self):
        for part in sorted(os.listdir(ASSETS)):
            with open(os.path.join(ASSETS, part, "build.gradle.kts.snippet")) as f:
                self.write(f"{part}/build.gradle.kts", f.read())
        self.commit()
        self.assertEqual(self.run_check(), (0, "house-style: clean\n"))

    def test_versions_and_plugins_outside_the_catalog_fail(self):
        self.write("build.gradle.kts", 'plugins {\n    id("io.micronaut.application") version "5.0.0"\n}\n'
                                       'dependencies {\n    implementation("org.assertj:assertj-core:3.27.7")\n}\n'
                                       'apply(plugin = "jacoco")\n')
        self.commit()
        code, out = self.run_check()
        self.assertEqual(code, 1)
        self.assertIn("build.gradle.kts:2: plugin version in a build file — declare it in gradle/libs.versions.toml", out)
        self.assertIn("build.gradle.kts:5: version literal in a build file", out)
        self.assertIn("build.gradle.kts:7: plugin applied outside the plugins block — apply it in plugins {", out)

    def test_eager_task_apis_fail_with_their_lazy_twin(self):
        self.write("build.gradle.kts", 'tasks.create("docs") { }\n'
                                       'tasks.getByName("test") { }\n'
                                       'tasks.withType<Test> { useJUnitPlatform() }\n'
                                       'tasks.all { group = "x" }\n'
                                       'val docs by tasks.creating\n'
                                       'afterEvaluate { }\n')
        self.commit()
        code, out = self.run_check()
        self.assertEqual(code, 1)
        self.assertIn("build.gradle.kts:1: eager task API — tasks.register(...)", out)
        self.assertIn("build.gradle.kts:2: eager task API — tasks.register(...)", out)
        self.assertIn("build.gradle.kts:3: eager task API: withType { } — configureEach", out)
        self.assertIn("build.gradle.kts:4: eager task API — configureEach", out)
        self.assertIn("build.gradle.kts:5: eager task API", out)
        self.assertIn("build.gradle.kts:6: afterEvaluate in a build file", out)
        self.assertIn("house-style: 6 finding(s)", out)

    def test_compatibility_settings_ask_for_a_toolchain(self):
        self.write("build.gradle.kts", "java {\n    sourceCompatibility = JavaVersion.VERSION_25\n}\n")
        self.commit()
        self.assertIn("build.gradle.kts:2: Java version set by source/targetCompatibility — java { toolchain", self.run_check()[1])

    def test_a_new_groovy_build_file_fails_but_an_edit_to_one_does_not(self):
        self.write("legacy/build.gradle", "dependencies { }\n")
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "legacy")
        self.git("branch", "-f", "main")
        self.write("legacy/build.gradle", "repositories { mavenCentral() }\n")
        self.write("app/build.gradle", "dependencies { }\n")
        self.commit()
        code, out = self.run_check()
        self.assertEqual(code, 1)
        self.assertIn("app/build.gradle:1: Groovy build file added — write it in the Kotlin DSL: app/build.gradle.kts", out)
        self.assertNotIn("legacy/build.gradle:", out)

    def test_catalog_aliases_use_dashes(self):
        self.write("gradle/libs.versions.toml", '[versions]\nassertj = "3.27.7"\n[libraries]\n'
                                                'assertj_core = { module = "org.assertj:assertj-core", version.ref = "assertj" }\n')
        self.commit()
        code, out = self.run_check()
        self.assertEqual(code, 1)
        self.assertIn("gradle/libs.versions.toml:4: underscore in a version catalog alias — use dashes", out)
        self.assertIn("house-style: 1 finding(s)", out)

    def test_a_wrapper_needs_the_bin_distribution_and_its_checksum(self):
        props = "gradle/wrapper/gradle-wrapper.properties"
        self.write(props, "distributionUrl=https\\://services.gradle.org/distributions/gradle-9.5.0-all.zip\n")
        self.commit()
        code, out = self.run_check()
        self.assertEqual(code, 1)
        self.assertIn(f"{props}:1: -all Gradle distribution — point distributionUrl at gradle-<version>-bin.zip", out)
        self.assertIn(f"{props}:1: wrapper without distributionSha256Sum — set it to the SHA-256", out)

    def test_a_wrapper_with_its_checksum_passes(self):
        self.write("gradle/wrapper/gradle-wrapper.properties",
                   "distributionSha256Sum=0123abcd\ndistributionUrl=https\\://services.gradle.org/distributions/gradle-9.5.0-bin.zip\n")
        self.commit()
        self.assertEqual(self.run_check()[0], 0)

    def test_a_bad_base_is_blocked_never_clean(self):
        proc = subprocess.run(["python3", SCRIPT, "--repo", self.repo, "--base", "no-such-ref"], capture_output=True, text=True)
        self.assertEqual(proc.returncode, 2)
        self.assertIn("could not run", proc.stdout)


if __name__ == "__main__":
    unittest.main()

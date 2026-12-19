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

    def test_a_bad_base_is_blocked_never_clean(self):
        proc = subprocess.run(["python3", SCRIPT, "--repo", self.repo, "--base", "no-such-ref"], capture_output=True, text=True)
        self.assertEqual(proc.returncode, 2)
        self.assertIn("could not run", proc.stdout)


if __name__ == "__main__":
    unittest.main()

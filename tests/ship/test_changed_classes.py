"""Tests for changed-classes.py: run with `python3 -m unittest discover -s tests/ship -p 'test_*.py'`."""
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

# The developer's own git config must not reach the test repos: core.fsmonitor leaves a socket and a daemon in each.
os.environ.update(GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1")

SCRIPT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "skills", "ship", "scripts", "changed-classes.py")

PRICER = "src/main/java/com/acme/demo/domain/Pricer.java"
TOTALS = "src/main/java/com/acme/demo/domain/Totals.java"
PRICER_TEST = "src/test/java/com/acme/demo/domain/PricerTest.java"

BASE_FILES = {
    PRICER: "package com.acme.demo.domain;\n\nfinal class Pricer {}\n",
    TOTALS: "package com.acme.demo.domain;\n\nfinal class Totals {}\n",
    PRICER_TEST: "package com.acme.demo.domain;\n\nclass PricerTest {}\n",
    "README.md": "demo\n",
}


class ChangedClassesTest(unittest.TestCase):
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
        os.makedirs(os.path.dirname(self.path(rel)) or self.repo, exist_ok=True)
        with open(self.path(rel), "w") as f:
            f.write(text)

    def append(self, rel, text):
        with open(self.path(rel), "a") as f:
            f.write(text)

    def commit(self, message="change"):
        self.git("add", "-A")
        self.git("commit", "-q", "--allow-empty", "-m", message)

    def run_script(self, base="base", repo=None):
        self.commit()
        result = subprocess.run(
            [sys.executable, SCRIPT, "--repo", repo or self.repo, "--base", base], capture_output=True, text=True
        )
        return result.returncode, result.stdout, result.stderr

    def test_should_print_class_when_main_file_is_modified(self):
        self.append(PRICER, "// changed\n")

        result = self.run_script()

        self.assertEqual(result[:2], (0, "com.acme.demo.domain.Pricer\n"))

    def test_should_print_class_when_main_file_is_added(self):
        self.write("src/main/java/com/acme/demo/io/Wire.java", "package com.acme.demo.io;\n\nfinal class Wire {}\n")

        result = self.run_script()

        self.assertEqual(result[:2], (0, "com.acme.demo.io.Wire\n"))

    def test_should_print_sorted_comma_list_when_several_classes_change(self):
        self.append(TOTALS, "// changed\n")
        self.append(PRICER, "// changed\n")

        result = self.run_script()

        self.assertEqual(result[:2], (0, "com.acme.demo.domain.Pricer,com.acme.demo.domain.Totals\n"))

    def test_should_print_nothing_when_main_file_is_deleted(self):
        os.remove(self.path(PRICER))

        result = self.run_script()

        self.assertEqual(result[:2], (0, ""))

    def test_should_print_new_name_only_when_main_file_is_renamed(self):
        self.git("mv", PRICER, "src/main/java/com/acme/demo/domain/Quoter.java")

        result = self.run_script()

        self.assertEqual(result[:2], (0, "com.acme.demo.domain.Quoter\n"))

    def test_should_print_nothing_when_only_test_file_changes(self):
        self.append(PRICER_TEST, "// changed\n")

        result = self.run_script()

        self.assertEqual(result[:2], (0, ""))

    def test_should_print_nothing_when_only_non_java_file_changes(self):
        self.append("README.md", "more\n")
        self.write("src/main/resources/application.yml", "a: 1\n")

        result = self.run_script()

        self.assertEqual(result[:2], (0, ""))

    def test_should_skip_package_info_when_it_changes(self):
        self.write("src/main/java/com/acme/demo/domain/package-info.java", "package com.acme.demo.domain;\n")

        result = self.run_script()

        self.assertEqual(result[:2], (0, ""))

    def test_should_print_class_when_file_sits_in_a_module(self):
        self.write("orders/src/main/java/com/acme/orders/Order.java", "package com.acme.orders;\n\nfinal class Order {}\n")

        result = self.run_script()

        self.assertEqual(result[:2], (0, "com.acme.orders.Order\n"))

    def test_should_ignore_uncommitted_change_when_head_is_unchanged(self):
        self.commit()
        self.append(PRICER, "// not committed\n")

        result = subprocess.run(
            [sys.executable, SCRIPT, "--repo", self.repo, "--base", "base"], capture_output=True, text=True
        )

        self.assertEqual((result.returncode, result.stdout), (0, ""))

    def test_should_exit_two_when_base_ref_is_missing(self):
        self.append(PRICER, "// changed\n")

        code, out, err = self.run_script(base="no-such-ref")

        self.assertEqual((code, out, "git failed" in err), (2, "", True))

    def test_should_exit_two_when_directory_is_not_a_repo(self):
        other = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, other)

        code, out, err = self.run_script(repo=other)

        self.assertEqual((code, out, "git failed" in err), (2, "", True))


if __name__ == "__main__":
    unittest.main()

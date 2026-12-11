"""Tests for check-versions.py: run with `python3 -m unittest discover -s scripts -p 'test_*.py'`."""
import contextlib
import glob
import importlib.util
import io
import os
import tempfile
import unittest
import urllib.error

SCRIPT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "check-versions.py")
SPEC = importlib.util.spec_from_file_location("check_versions", SCRIPT)
check_versions = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(check_versions)

CATALOG = """\
# The last versions the kit proved together.
[versions]
archunit = "1.5.1"
spotless = "8.12.0"
checkstyle = "14.5.0"

[libraries]
archunit-junit5 = { module = "com.tngtech.archunit:archunit-junit5", version.ref = "archunit" }

[plugins]
spotless = { id = "com.diffplug.spotless", version.ref = "spotless" }
"""

ARCHUNIT = "https://repo1.maven.org/maven2/com/tngtech/archunit/archunit-junit5/maven-metadata.xml"
SPOTLESS = "https://plugins.gradle.org/m2/com/diffplug/spotless/com.diffplug.spotless.gradle.plugin/maven-metadata.xml"
CHECKSTYLE = "https://repo1.maven.org/maven2/com/puppycrawl/tools/checkstyle/maven-metadata.xml"
OASDIFF = "https://api.github.com/repos/oasdiff/oasdiff/releases/latest"
PITEST = "https://repo1.maven.org/maven2/org/pitest/pitest/maven-metadata.xml"
PITEST_PLUGIN = "https://plugins.gradle.org/m2/info/solidsoft/pitest/info.solidsoft.pitest.gradle.plugin/maven-metadata.xml"

SECOND_CATALOG = """\
[versions]
pitest-plugin = "1.19.0"
pitest = "1.30.2"

[plugins]
pitest = { id = "info.solidsoft.pitest", version.ref = "pitest-plugin" }
"""


def metadata(*versions, release=None):
    listed = "".join(f"<version>{version}</version>" for version in versions)
    tag = f"<release>{release}</release>" if release else ""
    return f"<metadata><versioning>{tag}<versions>{listed}</versions></versioning></metadata>".encode()


class CheckVersionsTest(unittest.TestCase):
    def setUp(self):
        handle, self.catalog = tempfile.mkstemp(suffix=".toml")
        with os.fdopen(handle, "w") as file:
            file.write(CATALOG)
        self.responses = {
            ARCHUNIT: metadata("1.4.0", "1.5.1", release="1.5.1"),
            SPOTLESS: metadata("8.11.0", "8.12.0", release="8.12.0"),
            CHECKSTYLE: metadata("14.4.0", "14.5.0", release="14.5.0"),
            OASDIFF: b'{"tag_name": "v1.42.0"}',
        }
        handle, self.script = tempfile.mkstemp(suffix=".sh")
        with os.fdopen(handle, "w") as file:
            file.write('#!/usr/bin/env bash\nOASDIFF_IMAGE="tufin/oasdiff:v1.42.0"\n')

    def tearDown(self):
        os.remove(self.catalog)
        os.remove(self.script)

    def fetch(self, url):
        response = self.responses.get(url)
        if response is None:
            raise urllib.error.HTTPError(url, 404, "Not Found", None, None)
        return response

    def run_check(self, *catalogs):
        out, err = io.StringIO(), io.StringIO()
        args = [arg for catalog in (self.catalog, *catalogs) for arg in ("--catalog", catalog)]
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = check_versions.main([*args, "--script", self.script], fetch=self.fetch)
        return code, out.getvalue(), err.getvalue()

    def second_catalog(self, text):
        handle, path = tempfile.mkstemp(suffix=".toml")
        with os.fdopen(handle, "w") as file:
            file.write(text)
        self.addCleanup(os.remove, path)
        return path

    def row(self, out, name):
        return next(line.split() for line in out.splitlines() if line.startswith(name + " "))

    def test_should_exit_zero_when_every_entry_is_current(self):
        code, out, _ = self.run_check()

        self.assertEqual(code, 0)
        self.assertEqual(self.row(out, "archunit-junit5"), ["archunit-junit5", "1.5.1", "1.5.1", "current"])
        self.assertEqual(self.row(out, "plugin spotless"), ["plugin", "spotless", "8.12.0", "8.12.0", "current"])
        self.assertEqual(self.row(out, "checkstyle"), ["checkstyle", "14.5.0", "14.5.0", "current"])

    def test_should_exit_one_when_a_newer_stable_release_exists(self):
        self.responses[CHECKSTYLE] = metadata("14.5.0", "14.6.0", "14.10.0", release="14.10.0")

        code, out, _ = self.run_check()

        self.assertEqual(code, 1)
        self.assertEqual(self.row(out, "checkstyle"), ["checkstyle", "14.5.0", "14.10.0", "behind"])

    def test_should_ignore_prereleases_when_finding_the_newest(self):
        self.responses[ARCHUNIT] = metadata(
            "1.5.1", "1.6.0-rc1", "1.6.0-M2", "1.6.0-beta", "1.6.0-alpha.3", "1.6.0-SNAPSHOT", release="1.6.0-RC1"
        )

        code, out, _ = self.run_check()

        self.assertEqual(code, 0)
        self.assertEqual(self.row(out, "archunit-junit5"), ["archunit-junit5", "1.5.1", "1.5.1", "current"])

    def test_should_exit_two_when_an_artifact_is_missing(self):
        del self.responses[SPOTLESS]

        code, out, err = self.run_check()

        self.assertEqual(code, 2)
        self.assertEqual(self.row(out, "plugin spotless"), ["plugin", "spotless", "8.12.0", "?", "error"])
        self.assertIn("404", err)

    def test_should_exit_two_when_metadata_is_malformed(self):
        self.responses[ARCHUNIT] = b"<metadata><versioning>"

        code, out, err = self.run_check()

        self.assertEqual(code, 2)
        self.assertEqual(self.row(out, "archunit-junit5"), ["archunit-junit5", "1.5.1", "?", "error"])
        self.assertIn("malformed", err)

    def test_should_exit_two_when_a_version_has_no_source(self):
        with open(self.catalog, "w") as file:
            file.write(CATALOG.replace('checkstyle = "14.5.0"', 'checkstyle = "14.5.0"\nmystery = "1.0"'))

        code, _, err = self.run_check()

        self.assertEqual(code, 2)
        self.assertIn("mystery", err)

    def test_should_read_several_fragments_as_one_catalog_when_given_twice(self):
        self.responses[PITEST] = metadata("1.30.2", release="1.30.2")
        self.responses[PITEST_PLUGIN] = metadata("1.19.0", release="1.19.0")

        code, out, _ = self.run_check(self.second_catalog(SECOND_CATALOG))

        self.assertEqual(code, 0)
        self.assertEqual(self.row(out, "plugin pitest"), ["plugin", "pitest", "1.19.0", "1.19.0", "current"])
        self.assertEqual(self.row(out, "pitest"), ["pitest", "1.30.2", "1.30.2", "current"])

    def test_should_exit_two_when_a_name_is_in_two_fragments(self):
        duplicate = self.second_catalog('[versions]\narchunit = "1.5.0"\n')

        code, _, err = self.run_check(duplicate)

        self.assertEqual(code, 2)
        self.assertIn("archunit is in more than one fragment", err)

    def test_should_find_a_source_for_every_kit_version_when_reading_the_default_fragments(self):
        paths = sorted(glob.glob(check_versions.DEFAULT_CATALOGS, recursive=True))

        names = [name for name, _, _ in check_versions.entries(check_versions.load_catalogs(paths))]

        self.assertEqual({path.split("/assets/")[1].split("/")[0] for path in paths}, {"base", "mutation", "deps"})
        self.assertTrue({"archunit-junit5", "plugin pitest", "plugin dependency-analysis", "checkstyle"} <= set(names))

    def test_should_read_the_pinned_image_when_reading_the_default_script(self):
        rows, errors = check_versions.check_image(check_versions.DEFAULT_SCRIPT, lambda url: b'{"tag_name": "v0"}')

        self.assertEqual((rows[0][0], errors), ("image oasdiff", []))

    def test_should_exit_one_when_a_newer_oasdiff_release_exists(self):
        self.responses[OASDIFF] = b'{"tag_name": "v1.43.0"}'

        code, out, _ = self.run_check()

        self.assertEqual(code, 1)
        self.assertEqual(self.row(out, "image:oasdiff"), ["image:oasdiff", "1.42.0", "1.43.0", "behind"])

    def test_should_exit_two_when_the_oasdiff_release_cannot_be_read(self):
        self.responses[OASDIFF] = b"not json"

        code, out, err = self.run_check()

        self.assertEqual(code, 2)
        self.assertIn("oasdiff: cannot read the newest release", err)


if __name__ == "__main__":
    unittest.main()

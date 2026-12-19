#!/usr/bin/env python3
"""Report how far the kit's proven guardrail versions are behind the newest stable releases.

  check-versions.py [--catalog PATH ...] [--script PATH]

Reads the version catalog fragments as one catalog (default: every
skills/java-guardrails/assets/**/libs.versions.toml.fragment); a name in two fragments is an error. It also
reads the oasdiff image that Ship's scripts/api-diff.sh pins. Each library is looked up on Maven Central by its
`module`, each plugin on the Gradle Plugin Portal by its `id`, and each version that no library or plugin uses (a
tool version) by its entry in TOOLS. The newest stable release is the highest version in `maven-metadata.xml` that is
not a prerelease (-rc, -M1, -beta, -alpha, -SNAPSHOT and the like).

Prints one aligned row per entry: name, proven, newest, status (current, behind, ahead/unknown).

Exit 0 when every entry is current, 1 when any is behind or ahead/unknown, 2 when a fetch or parse fails or a
version has no source (never current on error).
"""
import argparse
import glob
import json
import os
import re
import sys
import tomllib
import urllib.request
import xml.etree.ElementTree as ElementTree

SKILLS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "skills")
DEFAULT_CATALOGS = os.path.join(SKILLS, "java-guardrails", "assets", "**", "libs.versions.toml.fragment")
DEFAULT_SCRIPT = os.path.join(SKILLS, "ship", "scripts", "api-diff.sh")
MAVEN_CENTRAL = "https://repo1.maven.org/maven2"
OASDIFF_RELEASE = "https://api.github.com/repos/oasdiff/oasdiff/releases/latest"
IMAGE_LINE = re.compile(r'^OASDIFF_IMAGE="[^":]+:v?([^"]+)"', re.MULTILINE)
PLUGIN_PORTAL = "https://plugins.gradle.org/m2"

# Versions the build reads with libs.versions.<name>.get(): no library or plugin names their coordinates.
TOOLS = {
    "google-java-format": "com.google.googlejavaformat:google-java-format",
    "checkstyle": "com.puppycrawl.tools:checkstyle",
    "pmd": "net.sourceforge.pmd:pmd-java",
    "jacoco": "org.jacoco:org.jacoco.agent",
    "pitest": "org.pitest:pitest",
    "pitest-junit5-plugin": "org.pitest:pitest-junit5-plugin",
}

PRERELEASE = re.compile(r"^(alpha|a|beta|b|rc|cr|m|milestone|snapshot|ea|preview|pre|dev)\d*$", re.IGNORECASE)


class CheckError(Exception):
    pass


def load_catalogs(paths):
    """Merge the fragments into one catalog: {section: {name: entry}}."""
    if not paths:
        raise CheckError("no catalog fragment found")
    merged = {}
    for path in paths:
        with open(path, "rb") as file:
            catalog = tomllib.load(file)
        for section, table in catalog.items():
            target = merged.setdefault(section, {})
            for name, entry in table.items():
                if name in target:
                    raise CheckError(f"[{section}] {name} is in more than one fragment ({path})")
                target[name] = entry
    return merged


def maven_url(module):
    group, artifact = module.split(":")
    return f"{MAVEN_CENTRAL}/{group.replace('.', '/')}/{artifact}/maven-metadata.xml"


def plugin_url(plugin_id):
    return f"{PLUGIN_PORTAL}/{plugin_id.replace('.', '/')}/{plugin_id}.gradle.plugin/maven-metadata.xml"


def resolve_version(entry, versions, name):
    version = entry.get("version")
    if isinstance(version, dict):
        ref = version.get("ref")
        if ref not in versions:
            raise CheckError(f"{name}: version.ref {ref!r} is not in [versions]")
        return ref, versions[ref]
    if isinstance(version, str):
        return None, version
    raise CheckError(f"{name}: no version")


def entries(catalog):
    """Yield (name, proven, metadata url) for each library, plugin and tool version."""
    versions = catalog.get("versions", {})
    used = set()
    for name, entry in catalog.get("libraries", {}).items():
        ref, proven = resolve_version(entry, versions, name)
        used.add(ref)
        yield name, proven, maven_url(entry["module"])
    for name, entry in catalog.get("plugins", {}).items():
        ref, proven = resolve_version(entry, versions, name)
        used.add(ref)
        yield f"plugin {name}", proven, plugin_url(entry["id"])
    for name, proven in versions.items():
        if name in used:
            continue
        if name not in TOOLS:
            raise CheckError(f"version {name!r} has no library, plugin or TOOLS entry")
        yield name, proven, maven_url(TOOLS[name])


def is_prerelease(version):
    return any(PRERELEASE.match(part) for part in re.split(r"[.\-+_]", version)) or "snapshot" in version.lower()


def version_key(version):
    parts = re.findall(r"\d+|[A-Za-z]+", version)
    return tuple((1, int(part), "") if part.isdigit() else (0, 0, part.lower()) for part in parts)


def newest_stable(metadata):
    try:
        root = ElementTree.fromstring(metadata)
    except ElementTree.ParseError as error:
        raise CheckError(f"malformed maven-metadata.xml: {error}") from error
    found = [v.text.strip() for v in root.iter("version") if v.text] + [
        r.text.strip() for r in root.iter("release") if r.text
    ]
    stable = [version for version in found if not is_prerelease(version)]
    if not stable:
        raise CheckError("no stable version in maven-metadata.xml")
    return max(stable, key=version_key)


def status(proven, newest):
    if proven == newest:
        return "current"
    if version_key(proven) < version_key(newest):
        return "behind"
    return "ahead/unknown"


def fetch_url(url):
    request = urllib.request.Request(url, headers={"User-Agent": "check-versions"})
    with urllib.request.urlopen(request, timeout=30) as response:
        return response.read()


def check(catalog, fetch):
    """Return rows (name, proven, newest, status) and errors."""
    rows, errors = [], []
    for name, proven, url in entries(catalog):
        try:
            newest = newest_stable(fetch(url))
        except CheckError as error:
            errors.append(f"{name}: {error} ({url})")
            rows.append((name, proven, "?", "error"))
            continue
        except OSError as error:
            errors.append(f"{name}: fetch failed: {error} ({url})")
            rows.append((name, proven, "?", "error"))
            continue
        rows.append((name, proven, newest, status(proven, newest)))
    return rows, errors


def check_image(script, fetch):
    """Return the oasdiff image row and errors: the tag pinned in api-diff.sh against the newest oasdiff release."""
    with open(script) as file:
        match = IMAGE_LINE.search(file.read())
    if not match:
        raise CheckError(f"no OASDIFF_IMAGE line in {script}")
    proven = match.group(1)
    try:
        newest = json.loads(fetch(OASDIFF_RELEASE))["tag_name"].removeprefix("v")
    except (OSError, ValueError, KeyError, TypeError) as error:
        return [("image oasdiff", proven, "?", "error")], [f"oasdiff: cannot read the newest release: {error} ({OASDIFF_RELEASE})"]
    return [("image oasdiff", proven, newest, status(proven, newest))], []


def print_rows(rows):
    table = [("name", "proven", "newest", "status")] + rows
    widths = [max(len(row[i]) for row in table) for i in range(3)]
    for row in table:
        print("  ".join(cell.ljust(width) for cell, width in zip(row[:3], widths)) + "  " + row[3])


def main(argv=None, fetch=fetch_url):
    parser = argparse.ArgumentParser(description="Compare the proven guardrail versions with the newest releases.")
    parser.add_argument("--catalog", action="append", help="a version catalog fragment to read (repeat for more; "
                        "default: every java-guardrails part's fragment)")
    parser.add_argument("--script", default=DEFAULT_SCRIPT, help="script that pins the oasdiff image")
    args = parser.parse_args(argv)
    catalogs = args.catalog or sorted(glob.glob(DEFAULT_CATALOGS, recursive=True))
    try:
        catalog = load_catalogs(catalogs)
        rows, errors = check(catalog, fetch)
        image_rows, image_errors = check_image(args.script, fetch)
        rows, errors = rows + image_rows, errors + image_errors
    except (OSError, tomllib.TOMLDecodeError, CheckError, KeyError, ValueError) as error:
        print(f"check-versions: cannot read {', '.join(catalogs) or DEFAULT_CATALOGS}: {error}", file=sys.stderr)
        return 2
    print_rows([(name.replace("image ", "image:"), *rest) for name, *rest in rows])
    for error in errors:
        print(f"check-versions: {error}", file=sys.stderr)
    if errors:
        return 2
    return 0 if all(row[3] == "current" for row in rows) else 1


if __name__ == "__main__":
    sys.exit(main())

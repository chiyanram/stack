"""Tests for install.sh's promises: run with `python3 -m unittest discover -s scripts -p 'test_*.py'`.

install.sh writes only its skill, agent and rule files, never touches a repo's code or job files, never overwrites a file
Ship did not write, never commits, never pushes, and edits ~/.claude/settings.json only to add the safe rules.
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

# The developer's own git config must not reach the test repos: core.fsmonitor leaves a socket and a daemon in each.
os.environ.update(GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1")

KIT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INSTALL = os.path.join(KIT, "install.sh")
INSTALLED = (".agents/skills/", ".claude/skills/", ".claude/agents/", ".github/agents/", ".claude/rules/ship/", ".github/instructions/ship/")


def git(cwd, *args):
    return subprocess.run(["git", "-C", cwd, *args], capture_output=True, text=True, check=True).stdout


def read(path):
    with open(path) as f:
        return f.read()


def tree(root):
    """Every file and link under root, relative, with its bytes (links: their target)."""
    found = {}
    for folder, dirs, files in os.walk(root):
        dirs[:] = [d for d in dirs if d != ".git"]
        for name in files + [d for d in dirs if os.path.islink(os.path.join(folder, d))]:
            path = os.path.join(folder, name)
            rel = os.path.relpath(path, root)
            if os.path.islink(path):
                found[rel] = os.readlink(path)
            else:
                with open(path, "rb") as f:
                    found[rel] = f.read()
    return found


class InstallTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.tmp)
        self.home = os.path.join(self.tmp, "home")
        os.makedirs(self.home)
        # install.sh runs with another HOME, where a version manager's python3 shim can refuse to start (mise does).
        self.write(self.tmp, "bin/python3", f'#!/bin/sh\nexec "{sys.executable}" "$@"\n')
        os.chmod(os.path.join(self.tmp, "bin/python3"), 0o755)
        self.remote = os.path.join(self.tmp, "remote.git")
        subprocess.run(["git", "init", "-q", "--bare", self.remote], check=True)
        self.repo = os.path.join(self.tmp, "app")
        os.makedirs(os.path.join(self.repo, "src"))
        self.write(self.repo, "src/app.py", "print('app')\n")
        self.write(self.repo, ".gitignore", ".ship/\n")
        self.write(self.repo, ".ship/jobs/001-retry-limit/job.json", '{"stage": "build"}\n')
        # A skill and an agent the team wrote themselves, under names Ship also uses.
        self.write(self.repo, ".agents/skills/code/SKILL.md", "their own code skill\n")
        self.write(self.repo, ".claude/agents/builder.md", "their own builder\n")
        git(self.repo, "init", "-q", "-b", "main")
        git(self.repo, "-c", "user.name=t", "-c", "user.email=t@example.com", "add", "-A")
        git(self.repo, "-c", "user.name=t", "-c", "user.email=t@example.com", "commit", "-qm", "init")
        git(self.repo, "remote", "add", "origin", self.remote)
        git(self.repo, "push", "-q", "origin", "main")

    def write(self, root, rel, text):
        path = os.path.join(root, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w") as f:
            f.write(text)

    def install(self, *args, script=INSTALL):
        env = {"HOME": self.home, "PATH": os.path.join(self.tmp, "bin") + os.pathsep + os.environ["PATH"]}
        proc = subprocess.run(["sh", script, *args], capture_output=True, text=True, env=env, stdin=subprocess.DEVNULL)
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        return proc.stdout + proc.stderr

    def test_a_project_install_adds_only_skill_and_agent_files(self):
        before, head, remote = tree(self.repo), git(self.repo, "rev-parse", "HEAD"), git(self.remote, "show-ref")
        self.install("--project", self.repo)
        after = tree(self.repo)
        changed = sorted(p for p in after if before.get(p) != after[p])
        self.assertTrue(changed, "installed nothing")
        self.assertEqual([p for p in changed if not p.startswith(INSTALLED)], [])
        self.assertEqual([p for p in before if p not in after], [], "removed a file")
        self.assertEqual(git(self.repo, "rev-parse", "HEAD"), head, "committed")
        self.assertEqual(git(self.remote, "show-ref"), remote, "pushed")
        self.assertEqual(tree(self.home), {}, "a project install wrote into HOME")

    def test_each_installed_skill_carries_the_licence_and_the_third_party_notices(self):
        self.install("--user")
        skills = os.path.join(self.home, ".agents/skills")
        for name in os.listdir(skills):
            for f in ("LICENSE", "THIRD_PARTY_NOTICES.md"):
                self.assertEqual(read(os.path.join(skills, name, f)), read(os.path.join(KIT, f)), f"{name}/{f}")

    def test_an_install_never_overwrites_a_file_ship_did_not_write(self):
        out = self.install("--project", self.repo)
        self.assertEqual(read(os.path.join(self.repo, ".agents/skills/code/SKILL.md")), "their own code skill\n")
        self.assertEqual(read(os.path.join(self.repo, ".claude/agents/builder.md")), "their own builder\n")
        self.assertIn("was not installed by Ship", out)
        self.assertIn("was not written by Ship", out)

    def test_a_user_install_writes_only_under_the_host_folders_of_home(self):
        before = tree(self.repo)
        self.install("--user")
        self.assertEqual(tree(self.repo), before, "a user install changed the repo")
        tops = {p.split(os.sep)[0] for p in tree(self.home)}
        self.assertEqual(tops - {".agents", ".claude", ".copilot"}, set())
        self.assertFalse(os.path.exists(os.path.join(self.home, ".claude/settings.json")), "wrote settings unasked")

    def test_a_users_own_skill_that_they_linked_is_kept(self):
        self.write(self.home, ".agents/skills/testing/SKILL.md", "my own testing skill\n")
        os.makedirs(os.path.join(self.home, ".claude/skills"))
        os.symlink(os.path.join(self.home, ".agents/skills/testing"), os.path.join(self.home, ".claude/skills/testing"))
        out = self.install("--user")
        self.assertEqual(read(os.path.join(self.home, ".agents/skills/testing/SKILL.md")), "my own testing skill\n")
        self.assertIn("was not installed by Ship", out)

    def test_each_host_gets_the_native_rule_files_under_its_own_name(self):
        self.install("--user")
        claude = sorted(os.listdir(os.path.join(self.home, ".claude/rules/ship")))
        copilot = sorted(os.listdir(os.path.join(self.home, ".copilot/instructions/ship")))
        self.assertIn("gradle.md", claude)
        self.assertIn("gradle.instructions.md", copilot)
        self.assertEqual([f[:-3] for f in claude if f.endswith(".md")], [f[:-16] for f in copilot if f.endswith(".instructions.md")])
        self.assertNotIn("index.md", claude, "installed a file that is not a native rule")
        self.assertEqual(read(os.path.join(self.home, ".claude/rules/ship/gradle.md")), read(os.path.join(KIT, "skills/ship/rules/gradle.md")))

    def test_a_rules_folder_ship_did_not_write_is_kept(self):
        self.write(self.repo, ".claude/rules/ship/mine.md", "my rule\n")
        out = self.install("--project", self.repo)
        self.assertEqual(os.listdir(os.path.join(self.repo, ".claude/rules/ship")), ["mine.md"])
        self.assertIn("was not written by Ship", out)

    def test_a_project_path_with_a_space_installs_there(self):
        spaced = os.path.join(self.tmp, "my app")
        shutil.copytree(self.repo, spaced, symlinks=True)
        self.install("--project", spaced)
        self.assertTrue(os.path.islink(os.path.join(spaced, ".claude/skills/ship")))
        self.assertEqual(tree(self.home), {}, "a project install wrote into HOME")

    def test_a_skill_the_kit_dropped_is_removed_when_only_its_python_cache_is_left(self):
        # git pull deletes the skill's files but keeps the ignored __pycache__, so the folder stays in the kit.
        kit = os.path.join(self.tmp, "kit")
        shutil.copytree(KIT, kit, symlinks=True, ignore=shutil.ignore_patterns(".git", "worktrees", "__pycache__"))
        self.write(kit, "skills/factory/scripts/__pycache__/packs.cpython-313.pyc", "")
        self.write(self.home, ".agents/skills/factory/SKILL.md", "the old skill\n")
        self.write(self.home, ".agents/skills/factory/.installed-by-factory-kit", "")
        link = os.path.join(self.home, ".claude/skills/factory")
        os.makedirs(os.path.dirname(link))
        os.symlink(os.path.join(self.home, ".agents/skills/factory"), link)
        out = self.install("--user", script=os.path.join(kit, "install.sh"))
        self.assertIn("removed old skill factory", out)
        self.assertFalse(os.path.exists(os.path.join(self.home, ".agents/skills/factory")))
        self.assertFalse(os.path.lexists(link), "left a link to the removed skill")

    def test_clean_keeps_a_factory_folder_ship_did_not_write(self):
        self.write(self.repo, ".claude/skills/factory/notes.md", "mine\n")
        out = self.install("--project", self.repo, "--clean", self.repo)
        self.assertEqual(read(os.path.join(self.repo, ".claude/skills/factory/notes.md")), "mine\n")
        self.assertIn("it has no Ship marker", out)

    def test_a_failed_kit_check_shows_what_the_check_said(self):
        self.write(self.tmp, "broken/python3", "#!/bin/sh\necho 'stale: .claude/agents/builder.md'\nexit 1\n")
        os.chmod(os.path.join(self.tmp, "broken/python3"), 0o755)
        env = {"HOME": self.home, "PATH": os.path.join(self.tmp, "broken") + os.pathsep + os.environ["PATH"]}
        proc = subprocess.run(["sh", INSTALL, "--user"], capture_output=True, text=True, env=env, stdin=subprocess.DEVNULL)
        self.assertEqual(proc.returncode, 1)
        self.assertIn("stale: .claude/agents/builder.md", proc.stderr)
        self.assertIn("nothing installed", proc.stderr)
        self.assertEqual(tree(self.home), {}, "installed from a kit that failed its check")

    def test_settings_change_only_to_add_the_safe_rules(self):
        settings = os.path.join(self.home, ".claude/settings.json")
        mine = '{\n  "permissions": {\n    "allow": [\n      "Bash(make test)"\n    ]\n  }\n}\n'
        self.write(self.home, ".claude/settings.json", mine)
        self.install("--user")
        self.assertEqual(read(settings), mine, "edited settings without --add-safe-rules")
        self.install("--user", "--add-safe-rules")
        allow = json.loads(read(settings))["permissions"]["allow"]
        self.assertEqual(allow[0], "Bash(make test)")
        self.assertEqual([r for r in allow if "push" in r or "commit" in r], [], "a safe rule allows push or commit")


if __name__ == "__main__":
    unittest.main()

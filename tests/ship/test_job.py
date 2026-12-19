"""Tests for job.py: run with `python3 -m unittest discover -s tests/ship -p 'test_*.py'`."""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

from test_spec_lint import DESIGN, SPEC

os.environ.update(GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1")

SCRIPT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "skills", "ship", "scripts", "job.py")


class JobTest(unittest.TestCase):
    def setUp(self):
        self.root = os.path.realpath(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.root)
        self.repo = os.path.join(self.root, "svc")
        self.wt = os.path.join(self.root, "svc.ship", "001-t1")
        os.makedirs(self.repo)
        self.git(self.repo, "init", "-q", "-b", "main")
        self.git(self.repo, "config", "user.email", "test@example.com")
        self.git(self.repo, "config", "user.name", "test")
        self.git(self.repo, "config", "commit.gpgsign", "false")
        self.write(os.path.join(self.repo, "a.txt"), "a\n")
        self.git(self.repo, "add", "-A")
        self.git(self.repo, "commit", "-q", "-m", "feat: a")
        self.git(self.repo, "worktree", "add", "-q", self.wt, "-b", "ticket", "main")
        self.job_dir = self.job("new", os.path.join(self.root, "ship"), "001-reserve", "Reserve a book").stdout.strip()
        self.ticket_dir = os.path.join(self.job_dir, "tickets", "t1")
        os.makedirs(self.ticket_dir)

    def git(self, repo, *args):
        return subprocess.run(["git", "-C", repo, *args], capture_output=True, text=True, check=True).stdout.strip()

    def write(self, path, text):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w") as f:
            f.write(text)

    def file(self, name, text="x\n"):
        self.write(os.path.join(self.job_dir, name), text)

    def job(self, *args):
        return subprocess.run([sys.executable, SCRIPT, *args], capture_output=True, text=True)

    def to(self, *args):
        return self.job("to", self.job_dir, *args)

    def state(self):
        with open(os.path.join(self.job_dir, "job.json")) as f:
            return json.load(f)

    def moved(self, *args):
        result = self.to(*args)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertTrue(result.stdout.startswith("MOVED: "), result.stdout)

    def refused(self, *args, says):
        result = self.to(*args)
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertTrue(result.stdout.startswith("NOT MOVED: "), result.stdout)
        self.assertIn(says, result.stdout)

    def at_tickets(self, ticket=None):
        """A job past plan approval with one ticket whose worktree exists."""
        self.file("spec.md", SPEC)
        self.file("design.md", DESIGN)
        self.file("approval.md", "Start the build: yes\n")
        self.moved("tickets")
        ticket = ticket or {"id": "t1", "repo": "svc", "after": [], "worktree": self.wt, "slices": 1}
        self.assertEqual(self.job("push", self.job_dir, "tickets=" + json.dumps(ticket)).returncode, 0)

    def built(self):
        self.at_tickets()
        self.moved("t1", "build")
        self.write(os.path.join(self.ticket_dir, "build.md"), "# Build\n\n## Slice 1\n\ndone\n")

    def checked(self):
        self.built()
        self.moved("t1", "checks")
        self.checks_file()

    def checks_file(self, n=1, result="RESULT: GREEN", sha=None):
        sha = sha or self.git(self.wt, "rev-parse", "--short", "HEAD")
        self.write(os.path.join(self.ticket_dir, f"checks-{n}.md"), f"{result}\n\n# Checks at {sha}\n")

    def review(self, lens, verdict="VERDICT: PASS", n=1, sha=None):
        sha = sha or self.git(self.wt, "rev-parse", "HEAD")
        self.write(os.path.join(self.ticket_dir, f"round-{n}", f"review-{lens}.md"), f"{verdict}\nReviewed: {sha}\n")

    # the job

    def test_research_needs_its_questions(self):
        self.refused("research", says="questions.md is missing")
        self.file("questions.md")
        self.moved("research")
        self.assertEqual(self.state()["stage"], "research")

    def test_interview_needs_the_research(self):
        self.refused("interview", says="research.md is missing")

    def test_spec_needs_a_finished_interview(self):
        self.file("interview.md", "Q1: …\n\n## Intent\n\nyes\n")
        self.refused("spec", says="no `## Path` section")
        self.file("interview.md", "## Intent\n\nyes\n\n## Path\n\none ticket\n")
        self.moved("spec")

    def profile(self, stack="java=25"):
        self.write(os.path.join(self.root, "ship", "repos", "svc.md"), f"# svc\n\nstack: {stack}\n")

    def test_spec_on_the_short_path_needs_no_interview(self):
        self.assertEqual(self.job("set", self.job_dir, "path.short=true").returncode, 0)
        self.refused("spec", says="`repos` is not recorded")
        self.job("set", self.job_dir, 'repos=["svc"]')
        self.profile()
        self.moved("spec")

    def test_the_short_path_is_refused_where_the_sort_script_refuses_it(self):
        self.job("set", self.job_dir, "path.short=true")
        self.job("set", self.job_dir, 'repos=["svc"]')
        self.profile("java=unknown")
        self.refused("spec", says="the short path is not allowed: svc: profile stack: java unknown")
        self.job("set", self.job_dir, 'repos=["svc", "web"]')
        self.profile()
        self.write(os.path.join(self.root, "ship", "repos", "web.md"), "stack: node=24\n")
        self.refused("spec", says="the job touches 2 repos")

    def test_go_needs_a_spec_that_passes_the_lint(self):
        self.file("spec.md", SPEC.replace("  Then  it shows \"available\"\n", ""))
        self.file("design.md", DESIGN)
        self.refused("approval", says="AC-2")
        self.file("spec.md", SPEC)
        self.moved("approval")

    def test_go_needs_the_gate_when_the_design_was_designed_twice(self):
        self.file("spec.md", SPEC)
        self.file("design.md", DESIGN)
        self.file("designs/option-1.md")
        self.moved("design-review")
        self.refused("approval", says="design-review.md has no VERDICT line")
        self.file("design-review.md", "VERDICT: CHANGES\n")
        self.refused("design-review", says="the design review runs once per job")
        self.moved("approval")

    def test_tickets_needs_the_go_answers(self):
        self.file("spec.md", SPEC.replace("## Decisions\n\nnone", "## Decisions\n\n- spec-1 Retry limit: a) 3 b) 5. Recommend a.\n- spec-10 Queue size: a) 10 b) 20."))
        self.file("design.md", DESIGN)
        self.refused("tickets", says="approval.md is missing")
        self.file("approval.md", "spec-10: a\n")
        self.refused("tickets", says="spec-1 has no `spec-1: <answer>` line")
        self.file("approval.md", "spec-1: accepted recommendation\nspec-10: a\n")
        self.moved("tickets")

    def test_an_answer_against_the_recommendation_needs_the_spec_rewritten(self):
        spec = SPEC.replace("## Decisions\n\nnone", "## Decisions\n\n- spec-1: Retry limit? a) 3 b) 5. Recommend a.")
        self.file("spec.md", spec)
        self.file("design.md", DESIGN)
        self.file("approval.md", "spec-1: b\n")
        self.refused("tickets", says="Rewrite the spec and design for `b`")
        self.file("spec.md", spec.replace("Recommend a.", "Recommend a.\n  Decided: b"))
        self.moved("tickets")

    def test_a_short_job_with_nothing_to_ask_needs_no_go_file(self):
        self.file("spec.md", SPEC)
        self.file("design.md", DESIGN)
        self.refused("tickets", says="approval.md is missing")
        self.job("set", self.job_dir, "path.short=true")
        self.moved("tickets")

    def test_a_short_job_with_a_one_way_mark_needs_the_go_file(self):
        self.file("spec.md", SPEC)
        self.file("design.md", DESIGN + "\nONE-WAY: the queue name\n")
        self.job("set", self.job_dir, "path.short=true")
        self.refused("tickets", says="approval.md is missing")

    def test_done_needs_every_ticket_merged(self):
        self.at_tickets()
        self.refused("done", says="t1 not merged")

    def test_a_job_that_ends_at_research_is_done_with_its_research(self):
        self.job("set", self.job_dir, 'path.end="research"')
        self.refused("done", says="research.md is missing")
        self.file("research.md")
        self.moved("done")

    def test_a_job_that_ends_at_prototype_is_done_with_its_pick(self):
        self.job("set", self.job_dir, 'path.end="prototype"')
        self.refused("done", says="interview.md is missing")
        self.file("interview.md")
        self.moved("done")

    def test_a_job_that_ends_at_design_is_done_with_a_linted_design_and_its_choices_answered(self):
        self.job("set", self.job_dir, 'path.end="design"')
        self.refused("done", says="spec.md")
        self.file("spec.md", SPEC.replace("## Decisions\n\nnone", "## Decisions\n\n- spec-1 Retry limit: a) 3 b) 5."))
        self.file("design.md", DESIGN)
        self.refused("done", says="spec-1 has no `spec-1: <answer>` line")
        self.file("approval.md", "Open: spec-1, the retry limit.\n")
        self.refused("done", says="spec-1 has no `spec-1: <answer>` line")
        self.file("approval.md", "- **spec-1**: a\n")
        self.moved("done")

    def test_a_design_with_no_choice_is_done_without_a_go_file(self):
        self.job("set", self.job_dir, 'path.end="design"')
        self.file("spec.md", SPEC)
        self.file("design.md", DESIGN)
        self.moved("done")

    def test_an_ended_job_goes_on_when_its_end_is_cleared(self):
        self.job("set", self.job_dir, 'path.end="research"')
        self.file("research.md")
        self.moved("done")
        self.job("set", self.job_dir, "path.end=null")
        self.moved("interview")
        self.refused("done", says="the job has no ticket")

    def test_a_map_needs_no_research_and_is_done_when_the_way_is_clear(self):
        self.refused("interview", says="research.md is missing")
        self.job("set", self.job_dir, 'path.end="map"')
        self.moved("interview")
        self.refused("done", says="map.md is missing")
        head = "## Destination\n\nA spec for retries.\n\n## Decisions\n\n- Limit: 3 (interview.md)\n\n"
        self.file("map.md", head + "## Open\n\n- [ask] Which queue?\n\n## Not yet clear\n\n- alerting\n")
        self.refused("done", says="1 item(s) under `## Open`")
        self.file("map.md", head + "## Open\n\nnone\n\n## Not yet clear\n\n- alerting\n")
        self.refused("done", says="under `## Not yet clear`")
        self.file("map.md", head + "## Open\n\n- none\n\n## Not yet clear\n\n## Out of scope\n\n- UI: later\n")
        self.refused("done", says="no line under `## Route`")
        self.file("map.md", head + "## Open\n\n## Not yet clear\n\n## Route\n\n- /ship @map.md add the retry queue\n")
        self.moved("done")

    def test_a_map_counts_prose_and_numbered_lines(self):
        self.job("set", self.job_dir, 'path.end="map"')
        self.moved("interview")
        head = "## Destination\n\nA spec for retries.\n\n## Open\n\nNothing.\n\n"
        self.file("map.md", head + "## Not yet clear\n\nWhether alerting belongs here.\n\n## Route\n\n1. add the queue\n")
        self.refused("done", says="under `## Not yet clear`")
        self.file("map.md", head + "## Not yet clear\n\nNone.\n\n## Route\n\n1. add the queue\n2. move the callers\n")
        self.moved("done")

    def test_an_unknown_end_is_refused(self):
        self.job("set", self.job_dir, 'path.end="reserch"')
        self.refused("done", says="It is one of research, design, prototype, map")

    def test_needs_human_and_stopped_need_no_evidence(self):
        self.moved("needs-human")
        self.moved("stopped")

    def test_an_unknown_stage_is_a_usage_error(self):
        result = self.to("building")
        self.assertEqual(result.returncode, 2)
        self.assertIn("is not a stage of a job", result.stderr)
        self.at_tickets()
        self.assertEqual(self.to("t1", "push").returncode, 2)
        self.assertEqual(self.to("t9", "build").returncode, 2)

    # set and push

    def test_set_cannot_change_a_stage(self):
        result = self.job("set", self.job_dir, 'stage="tickets"')
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("set cannot change a stage", result.stderr)
        self.assertEqual(self.state()["stage"], "queued")
        self.at_tickets()
        for expr in ('tickets.t1.stage="passed"', 'tickets=[{"id": "t1", "stage": "passed"}]'):
            self.assertNotEqual(self.job("set", self.job_dir, expr).returncode, 0, expr)
        self.assertEqual(self.state()["tickets"][0]["stage"], "waiting")

    def test_a_pushed_ticket_starts_at_waiting(self):
        self.at_tickets()
        self.assertEqual(self.state()["tickets"][0]["stage"], "waiting")
        result = self.job("push", self.job_dir, 'tickets={"id": "t2", "stage": "build"}')
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(len(self.state()["tickets"]), 1)

    def test_bad_input_gives_a_message_not_a_traceback(self):
        for args in (("to", os.path.join(self.root, "nowhere"), "research"),
                     ("set", self.job_dir, "title.x=1"),
                     ("set", self.job_dir, "tickets.5.slices=1"),
                     ("new", os.path.join(self.root, "ship"))):
            result = self.job(*args)
            self.assertNotEqual(result.returncode, 0, args)
            self.assertNotIn("Traceback", result.stderr, args)
            self.assertIn("job.py", result.stderr, args)

    def test_two_writers_at_once_keep_both_updates(self):
        writers = [subprocess.Popen([sys.executable, SCRIPT, "push", self.job_dir, f"repos=\"r{n}\""])
                   for n in range(8)]
        for writer in writers:
            writer.wait()
        self.assertEqual(sorted(self.state()["repos"]), [f"r{n}" for n in range(8)])

    def test_set_still_writes_other_values(self):
        self.at_tickets()
        self.assertEqual(self.job("set", self.job_dir, "tickets.t1.slices=2", 'stop={"kind": "awaiting-approval", "text": "answer the approval questions"}').returncode, 0)
        self.assertEqual(self.state()["tickets"][0]["slices"], 2)
        self.assertEqual(self.state()["stop"]["kind"], "awaiting-approval")

    def test_set_refuses_a_stop_of_another_shape(self):
        self.at_tickets()
        for stop in ("awaiting-approval", '"awaiting-approval"', '{"kind": "awaiting-approval"}', '{"kind": "later", "text": "x"}', '{"kind": "awaiting-approval", "text": " "}'):
            result = self.job("set", self.job_dir, f"stop={stop}")
            self.assertNotEqual(result.returncode, 0, stop)
            self.assertIn('"kind"', result.stderr)
            self.assertIsNone(self.state()["stop"])
        self.assertEqual(self.job("set", self.job_dir, 'stop={"kind": "needs-human", "text": "answer build-1"}').returncode, 0)
        self.assertEqual(self.job("set", self.job_dir, 'stop={"kind": "awaiting-merge", "text": "merge PR 412"}').returncode, 0)
        self.assertEqual(self.job("set", self.job_dir, "stop=null").returncode, 0)
        self.assertIsNone(self.state()["stop"])

    # a ticket

    def test_a_ticket_cannot_start_before_go(self):
        self.file("spec.md", SPEC)
        self.file("design.md", DESIGN)
        self.job("push", self.job_dir, "tickets=" + json.dumps({"id": "t1", "after": [], "worktree": self.wt}))
        self.refused("t1", "build", says="the job is at `queued`, not `tickets`")

    def test_build_needs_the_worktree_and_takes_the_snapshot(self):
        self.at_tickets({"id": "t1", "after": []})
        self.refused("t1", "build", says="does not exist")
        self.job("set", self.job_dir, "tickets.t1.worktree=" + json.dumps(self.wt))
        self.moved("t1", "build")
        self.assertTrue(os.path.exists(os.path.join(self.ticket_dir, "checkout.json")))

    def test_build_waits_for_its_after_tickets(self):
        self.at_tickets()
        self.job("push", self.job_dir, "tickets=" + json.dumps({"id": "t2", "after": ["t1"], "worktree": self.wt}))
        self.refused("t2", "build", says="t1 is `waiting`, not merged")

    def test_build_needs_a_spec_that_still_passes_the_lint(self):
        self.at_tickets()
        self.file("spec.md", SPEC.replace("  Then  it shows \"available\"\n", ""))
        self.refused("t1", "build", says="AC-2")

    def test_checks_needs_every_slice_section(self):
        self.built()
        self.job("set", self.job_dir, "tickets.t1.slices=2")
        self.refused("t1", "checks", says="no `## Slice 2` section")
        self.job("set", self.job_dir, "tickets.t1.slices=1")
        self.moved("t1", "checks")
        self.assertFalse(os.path.exists(os.path.join(self.ticket_dir, "checkout.json")))

    def test_checks_refuses_a_changed_main_checkout_until_the_human_accepts_it(self):
        self.built()
        self.write(os.path.join(self.repo, "a.txt"), "changed\n")
        self.refused("t1", "checks", says="a.txt")
        self.moved("t1", "build")  # a second builder turn keeps the open snapshot
        self.refused("t1", "checks", says="checkout-guard.py accept")
        self.assertFalse(self.to("t1", "checks", "--accept-checkout").stdout.startswith("MOVED"))
        guard = os.path.join(os.path.dirname(SCRIPT), "checkout-guard.py")
        state = os.path.join(self.ticket_dir, "checkout.json")
        accepted = subprocess.run([sys.executable, guard, "accept", self.repo, state], capture_output=True, text=True)
        self.assertEqual(accepted.stdout, "CHECKOUT: ACCEPTED\n- a.txt: new or changed\n")
        self.moved("t1", "checks")
        self.assertEqual(self.state()["tickets"][0]["acceptedCheckout"], ["a.txt: new or changed"])

    def test_checks_refuses_a_builder_turn_that_no_snapshot_covers(self):
        self.checked()
        self.write(os.path.join(self.wt, "b.txt"), "b\n")
        self.git(self.wt, "add", "-A")
        self.git(self.wt, "commit", "-q", "-m", "feat: b")
        self.refused("t1", "checks", says="no snapshot covers that builder turn")
        self.moved("t1", "needs-human")
        self.refused("t1", "checks", says="no snapshot covers that builder turn")
        self.moved("t1", "build")
        self.moved("t1", "checks")

    def test_checks_passes_when_the_builder_committed_only_in_its_worktree(self):
        self.built()
        self.write(os.path.join(self.wt, "b.txt"), "b\n")
        self.git(self.wt, "add", "-A")
        self.git(self.wt, "commit", "-q", "-m", "feat: b")
        self.moved("t1", "checks")

    def test_checks_needs_a_builder_turn_that_started_with_build(self):
        self.at_tickets()
        self.write(os.path.join(self.ticket_dir, "build.md"), "## Slice 1\n")
        self.refused("t1", "checks", says="was never at `build`")

    def test_checks_runs_again_with_no_builder_turn_between(self):
        self.checked()
        self.moved("t1", "needs-human")
        self.moved("t1", "checks")

    def test_review_needs_green_checks_at_head(self):
        self.built()
        self.moved("t1", "checks")
        self.refused("t1", "review", says="no checks file")
        self.checks_file(result="RESULT: RED")
        self.refused("t1", "review", says="not RESULT: GREEN")
        self.checks_file(sha="0000000")
        self.refused("t1", "review", says="Run the checks again")
        self.checks_file(n=2)
        self.moved("t1", "review")

    def test_passed_needs_checked_code_and_green_checks(self):
        self.built()
        self.review("code")
        self.refused("t1", "passed", says="Run `to t1 checks` first")
        self.moved("t1", "checks")
        self.refused("t1", "passed", says="no checks file")
        self.checks_file()
        self.moved("t1", "passed")

    def test_passed_needs_every_lens_of_the_round_to_pass_at_head(self):
        self.checked()
        self.refused("t1", "passed", says="no review round")
        self.job("set", self.job_dir, 'tickets.t1.lenses=["code", "security"]')
        self.review("code")
        self.refused("t1", "passed", says="round-1/review-security.md is missing")
        self.review("security", verdict="VERDICT: CHANGES")
        self.refused("t1", "passed", says="not VERDICT: PASS")
        self.review("security", sha="0" * 40)
        self.refused("t1", "passed", says="Run a new round")
        self.review("security")
        self.moved("t1", "passed")

    def test_passed_reads_the_last_round(self):
        self.checked()
        self.review("code", verdict="VERDICT: CHANGES", n=1)
        self.review("code", n=2)
        self.moved("t1", "passed")

    def test_pushed_waits_for_every_ticket_built_with_it(self):
        self.built()
        self.job("push", self.job_dir, "tickets=" + json.dumps({"id": "t2", "after": [], "worktree": self.wt, "slices": 1}))
        self.moved("t2", "build")
        self.moved("t1", "checks")
        self.checks_file()
        self.review("code")
        self.moved("t1", "passed")
        self.refused("t1", "pushed", says="no PR number is recorded")
        self.job("set", self.job_dir, "tickets.t1.pr.number=412")
        self.refused("t1", "pushed", says="t2 is `build`")
        self.moved("t2", "waiting")
        self.refused("t1", "pushed", says="t2 is `waiting` and can start")
        self.job("set", self.job_dir, 'tickets.t2.after=["t1"]')
        self.moved("t1", "pushed")

    def test_ready_runs_the_ready_check(self):
        self.checked()
        self.review("code")
        self.moved("t1", "passed")
        self.refused("t1", "ready", says="Only a pushed ticket gets the ready check")
        self.job("set", self.job_dir, "tickets.t1.pr.number=412")
        self.moved("t1", "pushed")
        self.refused("t1", "ready", says="the base is not recorded")
        self.job("set", self.job_dir, 'tickets.t1.base="main"')
        self.checks_file(n=2, result="RESULT: RED")
        self.refused("t1", "ready", says="checks-2.md is `RESULT: RED`")
        self.checks_file(n=3)
        self.moved("t1", "ready")
        self.moved("t1", "merged")
        self.refused("done", says="retro.md is missing")
        self.file("retro.md", "No change needed.\n")
        self.moved("done")

    def commit(self, name):
        self.write(os.path.join(self.wt, name), "x\n")
        self.git(self.wt, "add", "-A")
        self.git(self.wt, "commit", "-q", "-m", f"fix: {name}")

    def pushed(self):
        self.checked()
        self.review("code")
        self.moved("t1", "passed")
        self.job("set", self.job_dir, "tickets.t1.pr.number=412")
        self.moved("t1", "pushed")

    def test_ready_needs_a_pushed_ticket_with_no_open_builder_turn(self):
        self.pushed()
        self.job("set", self.job_dir, 'tickets.t1.base="main"')
        self.moved("t1", "build")
        self.refused("t1", "ready", says="Only a pushed ticket")

    def test_check_runs_the_push_gate_before_the_push(self):
        self.checked()
        self.review("code")
        self.moved("t1", "passed")
        result = self.job("check", self.job_dir, "t1", "pushed")
        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertEqual(result.stdout, "READY TO PUSH: t1\n")
        self.commit("late.txt")
        result = self.job("check", self.job_dir, "t1", "pushed")
        self.assertEqual(result.returncode, 1)
        self.assertIn("did not run at the worktree's HEAD", result.stdout)

    def test_an_open_build_or_review_decision_blocks_passed(self):
        self.checked()
        self.review("code")
        self.write(os.path.join(self.ticket_dir, "build.md"), "## Slice 1\n\ndone\n\n## Decision build-1\n\nUse the old client?\n")
        self.refused("t1", "passed", says="build-1 has no `build-1: <answer>` line")
        self.file("approval.md", "Start the build: yes\nbuild-1: b, keep the new client\n")
        self.moved("t1", "passed")

    def test_a_blank_answer_line_is_no_answer(self):
        self.file("spec.md", SPEC.replace("## Decisions\n\nnone", "## Decisions\n\n- spec-1: Retry limit? a) 3 b) 5\n- spec-2: Queue? a) x b) y"))
        self.file("design.md", DESIGN)
        self.file("approval.md", "spec-1:\nspec-2: a\n")
        self.refused("tickets", says="spec-1 has no")
        self.file("approval.md", "spec-1: Retry limit? a) 3 b) 5\nspec-2: a\n")
        self.refused("tickets", says="spec-1 has no")

    def test_later_stages_check_the_spec_again(self):
        self.checked()
        self.file("spec.md", SPEC.replace("## Decisions\n\nnone", "## Decisions\n\n- spec-1: Retry limit? a) 3 b) 5"))
        self.refused("t1", "review", says="The spec changed after the tickets started")

    def test_a_turn_that_skips_build_and_changes_the_main_checkout_is_caught(self):
        self.checked()
        self.write(os.path.join(self.repo, "stray.txt"), "x\n")
        self.refused("t1", "checks", says="stray.txt")

    def test_a_big_diff_needs_the_security_and_observability_lenses(self):
        self.at_tickets()
        self.job("set", self.job_dir, 'tickets.t1.base="main"')
        self.moved("t1", "build")
        for name in ("b.txt", "c.txt", "d.txt"):
            self.commit(name)
        self.write(os.path.join(self.ticket_dir, "build.md"), "## Slice 1\n\ndone\n")
        self.moved("t1", "checks")
        self.checks_file()
        self.review("code")
        self.refused("t1", "passed", says="review-security.md is missing")

    def tiny(self):
        return self.job("tiny", self.job_dir, "t1")

    def test_tiny_names_why_a_diff_is_not_tiny(self):
        self.at_tickets()
        self.job("set", self.job_dir, 'tickets.t1.base="main"')
        self.commit("Fix.java")
        self.assertEqual(self.tiny().stdout, "TINY: yes\n")
        self.commit("src/main/resources/application.yml")
        result = self.tiny()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue(result.stdout.startswith("TINY: no\n"), result.stdout)
        self.assertIn("application.yml is an app-setting file", result.stdout)

    def test_an_auth_file_needs_the_security_and_observability_lenses(self):
        self.at_tickets()
        self.job("set", self.job_dir, 'tickets.t1.base="main"')
        self.moved("t1", "build")
        self.commit("src/main/java/AuthFilter.java")
        self.write(os.path.join(self.ticket_dir, "build.md"), "## Slice 1\n\ndone\n")
        self.moved("t1", "checks")
        self.checks_file()
        self.review("code")
        self.refused("t1", "passed", says="review-security.md is missing")

    def test_tiny_refuses_an_unknown_ticket(self):
        self.at_tickets()
        self.assertEqual(self.job("tiny", self.job_dir, "t9").returncode, 2)

    def test_merged_needs_a_pushed_ticket(self):
        self.at_tickets()
        self.job("set", self.job_dir, "tickets.t1.pr.number=412")
        self.refused("t1", "merged", says="Only a pushed or ready ticket")
        self.assertEqual(self.state()["tickets"][0]["stage"], "waiting")

    def test_a_ci_fix_is_checked_and_reviewed_before_it_is_pushed_again(self):
        self.pushed()
        self.job("push", self.job_dir, "tickets=" + json.dumps({"id": "t2", "after": ["t1"], "worktree": self.wt, "slices": 1}))
        self.moved("t1", "build")
        self.commit("fix.txt")
        self.moved("t1", "checks")
        self.refused("t1", "pushed", says="did not run at the worktree's HEAD")
        self.checks_file(n=2)
        self.refused("t1", "pushed", says="round-1/review-code.md reviewed")
        self.review("code", n=2)
        self.moved("t2", "needs-human")  # a ticket that waits does not hold a second push
        self.moved("t1", "pushed")

    def test_a_job_with_tickets_is_not_done_at_its_end(self):
        self.at_tickets()
        self.job("set", self.job_dir, 'path.end="research"')
        self.file("research.md")
        self.refused("done", says="t1 not merged")

    def test_a_passed_ticket_in_a_repo_with_no_remote_finishes_the_job(self):
        self.checked()
        self.review("code")
        self.moved("t1", "passed")
        self.file("retro.md", "No change needed.\n")
        self.moved("done")

    def test_a_passed_ticket_in_a_repo_with_a_remote_does_not_finish_the_job(self):
        self.checked()
        self.review("code")
        self.moved("t1", "passed")
        self.git(self.repo, "remote", "add", "origin", "https://example.com/svc.git")
        self.file("retro.md", "No change needed.\n")
        self.refused("done", says="t1 not merged")

    def test_after_and_lenses_may_be_text(self):
        ticket = {"id": "t1", "after": "none", "lenses": "security, run", "worktree": self.wt, "slices": 1}
        self.at_tickets(ticket)
        self.moved("t1", "build")
        self.write(os.path.join(self.ticket_dir, "build.md"), "## Slice 1\n")
        self.moved("t1", "checks")
        self.checks_file()
        self.review("code")
        self.refused("t1", "passed", says="review-security.md is missing")
        self.job("push", self.job_dir, "tickets=" + json.dumps({"id": "t2", "after": "t1, t9", "worktree": self.wt}))
        self.refused("t2", "build", says="t9 is `unknown`, not merged")

    def test_a_ticket_with_no_worktree_moves_nowhere(self):
        self.built()
        self.job("set", self.job_dir, "tickets.t1.worktree=null")
        for stage in ("checks", "review", "passed", "pushed", "ready"):
            self.refused("t1", stage, says="does not exist")

    def test_a_review_names_its_commit_in_full_or_by_seven_characters(self):
        self.checked()
        for sha in ("", "a", self.git(self.wt, "rev-parse", "HEAD")[:6]):
            self.review("code", sha=sha or " ")
            self.refused("t1", "passed", says="Run a new round")
        self.review("code", sha=self.git(self.wt, "rev-parse", "HEAD")[:7])
        self.moved("t1", "passed")

    def test_an_id_is_one_folder_name(self):
        made = self.job("new", os.path.join(self.root, "ship"), "../../out", "x")
        self.assertNotEqual(made.returncode, 0)
        self.assertFalse(os.path.exists(os.path.join(self.root, "out")))
        self.at_tickets()
        pushed = self.job("push", self.job_dir, "tickets=" + json.dumps({"id": "../../t9", "worktree": self.wt}))
        self.assertNotEqual(pushed.returncode, 0)
        self.assertEqual([t["id"] for t in self.state()["tickets"]], ["t1"])


if __name__ == "__main__":
    unittest.main()

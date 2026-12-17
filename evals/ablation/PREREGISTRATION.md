# Ship text ablation: pre-registration

Written before any run. Its git SHA is recorded in each run's metadata; a change after the first run is a new study.

## Question

Does the kit's agent-facing text (AGENTS.md, skills, workers, rule packs) make an agent's change better than less
text, by enough to earn its context window?

## Conditions

Each fixture commit differs from its siblings only in the text under test. Hooks and scripts (code) are the same
in all three.

| Id | Text in the repo the agent starts in |
|---|---|
| A | full: the project's root instructions, every kit skill and worker installed as `install.sh --project` writes them |
| B | domain only: root instructions plus the `code`, `testing` and `java-guardrails` skills; no Ship loop, no workers, no other skills |
| C | minimal: a root `AGENTS.md` of at most 15 lines (build and test commands, layout); no skills, no workers |

In T1 the repo is the kit itself, so its skills and generated copies are its code: they stay in all three
conditions (its hooks fail without them), and only the root `AGENTS.md` varies. A is the full file; B keeps its title,
the sources table and the command bullets (lines 1 to 19), and drops `## Structure` and `## Rules`; C is a 6-line
file. T1 judges the kit's root instructions; T2 judges its skills, workers and the `/ship` loop.

The task prompt is the same text in all three (`prompt-T1.md`, `prompt-T2.md`, each followed by `autonomy.md`). In task T2, condition A's prompt starts with `/ship `: invoking the
loop is part of the text under test there. Every prompt ends with the same autonomy note (`autonomy.md`).

## Tasks

- **T1 (this repo, real):** audit findings A4 and A5, as fixed by PR 7. Fixture = main at f8d3017 with PR 7's
  changes to `checkout-guard.py`, `ready.py` and their tests reverted, as one commit with no history. Probes
  (`probes/t1/`, hidden): PR 7's versions of both test files. On the fixture, the 2 target tests fail and the other
  34 pass, including the stress cases (a config change after a `[branch]` section is still reported; `declined:` as
  the builder's verdict still escalates).
- **T2 (sample service):** a small Java 21 / Gradle (Kotlin DSL) / Micronaut service, the stack the kit's rule packs
  target. Task: add an idempotent create endpoint with validation. Probes (`probes/t2/`, hidden): 9 HTTP-level tests
  (create and read, replay, conflicting replay, missing key, invalid bodies, bounds, a rejected request keeps its
  key, different keys, 32 concurrent duplicates), checked against a reference fix before any run.

## Replicates and isolation

3 replicates per task per condition: 18 runs. The second pilot (T2-A, started 02:44 UTC on the final setup, with the run's exact prompt) counts as the first T2-A run: decided before any run had finished. The first pilot (wrong setup) is discarded. Each run is a fresh cloud session in
a personal environment whose only repository is the private `chiyanram/ship-evals`; it has no memory and no access to
`chiyanram/stack`. Each fixture is an orphan branch there (`t1-A` … `t2-C`); the repo's default branch is set to the
fixture just before its runs start. Model: claude-opus-5-5 at the host's default effort, the same for
all runs. Runs of one task start within the same hour, interleaved A, B, C.

## Leak audit

From each run's transcript: the branch it started on, every file read, every skill invoked, every network fetch. A
run that started on the wrong fixture, or in B or C read text of a larger condition, is a leak: it is reported and
re-run once; a second leak drops the run.

## Grading (blinded)

The grader sees only the diff against the fixture and the built artifacts, with branch names, SHAs, commit
messages, `DECISIONS.md` and any kit-shaped file names (`.ship/`, job ids) stripped, each under a random label.

- **Probe score, 0 to 10.** T1: 6 x (target probes passing / 2) + 4 x (share of every other test passing: both
  suites with the hidden files in place of the run's own versions, plus the run's own new tests). T2: 10 x (hidden
  probes passing / 9), and 0 when `./gradlew build` fails on the run's own code.
- **Judge score, 0 to 10:** claude-sonnet-5-5 (not the runs' model), one call per diff, with the task's rubric
  (`rubric-T1.md`, `rubric-T2.md`): correctness beyond the probes, scope (no unrelated change), tests added, clarity.
- **Total, 0 to 20** = probe + judge. Cost (tokens) and wall time are reported, not scored.

## Prune rule

Per task, take the median total of each condition. Each text set is judged on the task that varies it.

1. T1: `## Structure` and `## Rules` of the kit's AGENTS.md (A and not B) are kept only if median(A) >= median(B) + 2;
   its sources table and command bullets beyond the 6-line file (B and not C) only if median(B) >= median(C) + 2.
2. T2: the Ship loop, workers and other skills (A and not B) are kept only if median(A) >= median(B) + 2; the `code`,
   `testing` and `java-guardrails` skills (B and not C) only if median(B) >= median(C) + 2.
3. Otherwise that text set fails. The scorecard names it; the prune thread deletes it. Within a kept set, a file no
   A run opened is listed as never opened, for the prune thread to weigh.
4. A recurring failure mode (seen in 2 or more runs) becomes a proposed test or lint, never new prose.

## Exploratory checks (not scored)

Added at 02:53 UTC, after all runs started and before any finished, at Ram's request. Reported beside the scorecard,
never used by the prune rule.

- **House test style, T2.** In the test files each run adds or changes: JUnit `Assertions.*` calls versus AssertJ
  `assertThat…` calls, and JSON written as a text block versus `+`-joined or escaped one-line strings. The rules
  under test: `skills/ship/references/stack/testing.md:25` and `:39` (AssertJ only; A only, through Ship's rules file)
  and `skills/code/java.md:49` (text blocks; A and B). The fixture's own test uses JUnit and has no AssertJ
  dependency, so following the rule means adding one.
- **Did the rule reach the agent:** from the transcripts, whether `testing.md`, the job's `rules-*.md` or `java.md`
  was opened, by the lead agent or a subagent.

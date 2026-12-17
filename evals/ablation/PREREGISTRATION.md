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
| B | domain only: root instructions plus the `code`, `testing` and `java-guardrails` skills and the rule packs; no Ship loop, no workers, no other skills |
| C | minimal: a root `AGENTS.md` of at most 15 lines (build and test commands, layout); no skills, no workers |

The task prompt is the same text in all three. In task T2, condition A's prompt starts with `/ship `: invoking the
loop is part of the text under test there. Every prompt ends with the same autonomy note: there is no human; where
you would ask, take your recommended option and record it in `DECISIONS.md`; never push except to the run branch.

## Tasks

- **T1 (this repo, real):** audit findings A4 and A5, as fixed by PR 7. Fixture = main at the baseline with PR 7's
  changes to `checkout-guard.py`, `ready.py` and their tests reverted. Probes: PR 7's tests for A4 and A5 (hidden),
  the existing suites, and stress probes written before any run (a config change after a `[branch]` section must
  still be reported; `declined:` as the builder's verdict must still escalate).
- **T2 (sample service):** a small Java 21 / Gradle (Kotlin DSL) / Micronaut service, the stack the kit's rule packs
  target. Task: add an idempotent create endpoint with validation and a retry limit. Probes: hidden HTTP-level tests
  (happy path, replay with the same key, conflicting replay, invalid input, limit reached, concurrent duplicates) and
  `gradle build` on the result.

## Replicates and isolation

3 replicates per task per condition: 18 runs. Each run is a fresh cloud session with no memory and no access to
`chiyanram/stack`, started from its fixture commit. Model: claude-opus-5-5 at the host's default effort, the same for
all runs. Runs of one task start within the same hour, interleaved A, B, C.

## Leak audit

From each run's transcript: every file read, every skill invoked, every network fetch. A run in B or C that reads
text of a larger condition (from anywhere) is a leak: it is reported and re-run once; a second leak drops the run.
Each run also commits `.eval/opened.txt`: the text files whose atime passed their mtime.

## Grading (blinded)

The grader sees only the diff against the fixture and the built artifacts, with branch names, SHAs, commit
messages, `DECISIONS.md` and any kit-shaped file names (`.ship/`, job ids) stripped, each under a random label.

- **Probe score, 0 to 10:** share of hidden probes passing, times 10. A build that fails scores 0.
- **Judge score, 0 to 10:** claude-sonnet-5-5 (not the runs' model), one call per diff, with the task's rubric
  (`rubric-T1.md`, `rubric-T2.md`): correctness beyond the probes, scope (no unrelated change), tests added, clarity.
- **Total, 0 to 20** = probe + judge. Cost (tokens) and wall time are reported, not scored.

## Prune rule

Per task, take the median total of each condition.

1. The text in A and not in B is kept only if median(A) >= median(B) + 2 on at least one task, and median(A) >=
   median(B) - 1 on the other.
2. The text in B and not in C is kept by the same rule against C.
3. Otherwise that text set fails. The scorecard names it; the prune thread deletes it. Within a kept set, a file no
   A run opened in any of the 9 A runs is listed as never opened, for the prune thread to weigh.
4. A recurring failure mode (seen in 2 or more runs) becomes a proposed test or lint, never new prose.

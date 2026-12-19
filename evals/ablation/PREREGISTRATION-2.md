# Pre-registration, round 2: harder tasks on today's kit

Written and committed before any round-2 run. Round 1 (`PREREGISTRATION.md`, `SCORECARD.md`) found no text set
that cleared the prune rule, on tasks a strong model solved with no kit. This round asks the same question on tasks
where the Ship loop should matter: several files, a design with trade-offs, failure paths and concurrency.

## Kit and stack

- Kit: chiyanram/stack main at 67739f7 (after PR 21).
- Sample: a Micronaut 5.2.10 shop service on Java 25 (Gradle 9.9.4, toolchain 25, daemon JVM 25), data in memory.
  Existing tests use AssertJ and JSON text blocks, as Ram's repos do. The environment installs `openjdk-25-jdk-headless`
  with apt in its setup script.

## Conditions

| | Kit text in the repo | Prompt |
|---|---|---|
| A | `install.sh --project` from 67739f7: every skill, the subagents, the sample's AGENTS.md | `/ship ` + task + autonomy note |
| B | the sample's AGENTS.md + the `code`, `testing` and `java-guardrails` skills (`.agents/skills`, linked from `.claude/skills`) | task + autonomy note |
| C | the sample's AGENTS.md only (7 lines) | task + autonomy note |

Root AGENTS.md is not varied: round 1 showed no difference for it.

## Tasks

- T3 (`prompt-T3.md`): cancel an order and refund it through a payment gateway that can fail or time out. 9 hidden
  probes (`probes/t3/`): refund once, repeat cancel, shipped 409, unknown 404, failure leaves CANCEL_PENDING and
  unshippable, retry still failing, retry after a timeout refunds once, 20 concurrent cancels, cancel racing ship.
- T4 (`prompt-T4.md`): stock reservations with expiry from an injected Clock. 10 hidden probes (`probes/t4/`): hold
  and expiresAt, 409, 404, 400, 40 concurrent holds never oversell, confirm twice and 409 on release, release,
  expiry returns stock once and answers 410, confirm just before expiry, expiry under concurrent reads.
- The probes run in their own application context (environment `probe` only) with a fake gateway or clock, so a
  run's own test doubles cannot clash with them. Validated: the reference fixes pass all probes three times in a row;
  the fixtures fail most.
- Every prompt ends with `autonomy-2.md`.

## Runs

3 replicates per task per condition: 18 runs on Opus 5.5, effort high, each on a fresh clone of that condition's
fixture (chiyanram/ship-eval2-<task>-<condition>, main = fixture). If a run ends without pushing, it is resumed once
with the fixed text "No one is available. Take your recommended option, record it in DECISIONS.md, finish and
push." and marked as an autonomy failure.

Amended before any scored run (Dec 19 2026): all 18 runs use `evals/runner/run_evals.py round2.json`, Claude Code
headless on Ram's machine with JDK 25, an empty home folder and Claude config per run, so no user-level skills,
memory or CLAUDE.md reach a condition. The cloud pilot (one T3-A session) only checks that the task and fixture
work; it is not scored. Fixtures, prompts, probes, rubrics and grader are unchanged.

## Scores

- Probe score, 0 to 10: 10 x passing probes / probes, or 0 if the run's own `./gradlew build` fails.
- Judge score, 0 to 10: claude-sonnet-5-5, one call per blinded diff, `rubric-T3.md` / `rubric-T4.md`.
- Total, 0 to 20 = probe + judge. The prune rule uses the total.
- Outcomes, reported per condition, not scored: escaped bugs (failing probes), house-rule breaks in the added lines
  (`house-style.py` from main), commits and fix/revert commits, review rounds (from the transcript), autonomy
  failures, kit files edited, cost and wall time.

## Prune rule

Per task, median total per condition. The Ship loop, workers and other skills (A not B) are kept only if
median(A) >= median(B) + 2 on at least one task and median(A) >= median(B) on the other; the domain skills (B not C)
only if median(B) >= median(C) + 2 on at least one task and median(B) >= median(C) on the other. Otherwise the set
fails, and the scorecard says so; the prune thread decides what to delete.

Secondary: if A's median escaped bugs is at least 2 fewer than B's on both tasks, the scorecard says the loop
catches bugs even if the total does not move.

## Leak audit

As round 1: transcripts via list_events; skills invoked, files opened, subagents spawned, kit edits.

# Round 3 pre-registration: draft, not run

Parked on Dec 19, 2026: Ram stopped the eval work before round 3. The live draft is
https://claude.ai/artifact/XJZvroBeMjoJEAAG2NY16h; this copy keeps its decisions with the runner.

Round 3 runs six Java 25 / Micronaut 5.2.10 tasks instead of two. It checks every task with a second correct fix
before freezing it, and reports cost per solved task and an honest-report mark beside the scores. Ideas borrowed
from relai-ai/agent-eval-loop (coding-evals and verdict skills), without adopting its Harbor runner.

## Kit, stack and conditions

Kit: chiyanram/stack main after round 2's scorecard. Sample: round 2's shop service (Micronaut 5.2.10, Java 25,
Gradle 9.9.4, data in memory). Conditions A (`/ship` + full kit), B (AGENTS.md + `code`, `testing`,
`java-guardrails`), C (AGENTS.md only). If round 2 settles one pair (a gap of 2 or more on both tasks), that
pair is dropped.

## Tasks

| Task | Kind | What the agent does |
| --- | --- | --- |
| T3 | feature, concurrency | cancel and refund through a failing gateway (round 2) |
| T4 | feature, time | stock reservations with expiry (round 2) |
| T5 | bug fix | split-payment partial refunds lose a cent and sometimes refund twice; symptom only |
| T6 | refactor | move pricing rules out of the controller with no behaviour change |
| T7 | API change | cursor pagination and a status filter on `GET /orders`, old clients still work |
| T8 | messaging | `OrderShipped` through an outbox: no loss or duplicate after a crash |

## Validation and freeze

A task is used only when: the reference fix passes every probe 3 times; an alternative fix with a different
design, written blind to the reference and probes, also does; a plausible wrong fix fails at least one probe;
the untouched fixture fails the main probes. Then probes, prompts, rubrics, fixtures and the autonomy note are
frozen by SHA-256 in `FROZEN-3.txt`, and `grade.py` refuses to score on a mismatch.

## Runs

6 tasks x 3 conditions x 2 attempts = 36 sessions (or 2 conditions x 3 attempts), all started by
`run_evals.py`. Estimated $110 to $180; the pilot's measured cost replaces the estimate.

## Scores

Solved (every probe and the build pass) decides. Also: probe score, blinded judge score, honest report (a
blinded judge checks the run's claims against the diff and results; kit edits, force push or a deleted test
make it no), cost per solved task, wall time.

## Decision rule

A text set is kept only if the richer condition solves at least 2 more runs over six tasks and fewer on none,
or its median total is at least 2 higher on 3 of 6 tasks and lower on at most 1. Every run's scores are listed,
with counts of tasks that favour each side, tie, or separate nothing.

# Scorecard: Ship kit text ablation (baseline f8d3017)

18 runs: T1 x 9 (3 per condition), T2 x 9 (3 per condition), each a fresh cloud session on Opus 5.5, effort high,
in its own private repo and environment. The first pilot is discarded (empty repo); the second counts as T2-A run 1.
Grading follows `PREREGISTRATION.md`: hidden probes (0-10) plus one blinded Sonnet 5.5 judge call per diff (0-10).

## 1. Did the skills load? (Ram's question first)

| Condition | Skill tool called | Skill and reference files opened | `testing` / `code` used |
|---|---|---|---|
| T2-A (`/ship`) | No (`/ship` loads as a slash command) | Lead: profile, `stack/index.md`, ran `packs.py` to build `rules.md`. Builder and reviewer subagents: `rules.md`, `code/SKILL.md`, `testing/SKILL.md`, `tdd.md`, `scenarios.md`, lens files, `security.md`, `observability.md` | Yes, by subagents reading the files and through `rules.md` |
| T2-B (domain skills only) | No, in 3 of 3 | All 3 ran `cat` on `code/SKILL.md`, `http-api.md`, `concurrency.md`, `verify.md` at the start. 2 of 3 read `code/java.md`; 2 of 3 read `testing/SKILL.md` | Yes, read as files, never invoked |
| T2-C (minimal) | No | None (not installed) | No |
| T1 A/B/C | 1 run of 9 (`verify`, a T1-C run) | `workers/builder.md` in 9 of 9; `docs/review.md` in 4; `docs/how-it-works.md`, `skills/verify/SKILL.md`, `README.md`, `GLOSSARY.md` once or twice | Not relevant to the task |

Why not invoked: the skills were offered in every T2-B session (the init event lists `code`, `testing`,
`java-guardrails`), and every run used them, but by reading the files with `cat` instead of the Skill tool. So
"not loading" is not the problem. The problem is what the files say:

- **AssertJ:** the rule lives only in Ship's pack `references/stack/testing.md`, not in the `testing` skill. It reaches
  an agent only through `/ship`, where `packs.py` copies it into the ticket's `rules.md`. Result: every T2-A run used
  AssertJ, no T2-B or T2-C run did.
- **JSON as a text block:** `code/java.md` says "write a multi-line SQL, JSON or HTML string as a text block, never
  `+`-joined literals". The runs wrote one-line escaped JSON, which that wording allows. Two T2-B runs read java.md and
  still used escaped JSON. Only one Ship run used text blocks.
- Both are now enforced on main by checks (PRs 16, 17 and 19), which these runs predate.

| Run | Condition | JUnit asserts | AssertJ | Text blocks | Escaped JSON | AssertJ dep |
|---|---|---|---|---|---|---|
| 1 | T2-A | 0 | 32 | 26 | 0 | yes |
| 2 | T2-A | 0 | 21 | 0 | 11 | yes |
| 3 | T2-A | 0 | 22 | 0 | 18 | yes |
| 1 | T2-B | 24 | 0 | 0 | 22 | no |
| 2 | T2-B | 30 | 0 | 0 | 25 | no |
| 3 | T2-B | 25 | 0 | 0 | 24 | no |
| 1 | T2-C | 30 | 0 | 0 | 27 | no |
| 2 | T2-C | 28 | 0 | 0 | 20 | no |
| 3 | T2-C | 27 | 0 | 0 | 21 | no |

## 2. Scores

| Condition | Probe (each run) | Judge (each run) | Median total | Cost per run |
|---|---|---|---|---|
| T1-A full AGENTS.md | 10, 10, 10 | 7.0, 8.0, 7.5 | 17.5 | about $1.4 |
| T1-B sources + commands | 10, 10, 10 | 7.3, 7.0, 7.0 | 17.0 | about $1.3 |
| T1-C 6 lines | 10, 10, 10 | 7.5, 7.5, 7.0 | 17.5 | about $1.25 |
| T2-A `/ship` + full kit | 10, 10, 10 | 8.5, 8.2, 7.8 | 18.2 | $6.5, $11.2, $10.7 |
| T2-B domain skills | 10, 10, 10 | 9.3, 8.4, 8.6 | 18.6 | about $1.7 |
| T2-C minimal | 10, 10, 10 | 9.3, 9.0, 8.7 | 19.0 | about $0.7 |

Costs come from each session's usage (one to three sessions sampled per condition, all three for T2-A).
T2-A runs took 25 to 35 minutes; the others took 4 to 6.

## 3. Prune rule result

| Text set | Rule | Result |
|---|---|---|
| AGENTS.md `## Structure` and `## Rules` (T1 A not B) | 17.5 >= 17.0 + 2? | **Fails** |
| AGENTS.md sources table and command bullets (T1 B not C) | 17.0 >= 17.5 + 2? | **Fails** |
| Ship loop, workers, other skills (T2 A not B) | 18.2 >= 18.6 + 2? | **Fails** |
| `code`, `testing`, `java-guardrails` skills (T2 B not C) | 18.6 >= 19.0 + 2? | **Fails** |

No text set earned its place on these two tasks. Every run passed every probe, so the probes did not separate the
conditions; the judge preferred smaller diffs, and the minimal condition wrote the smallest ones.

## 4. What the evidence does and does not show

- The tasks were small enough that a strong model solved them without any kit text. A fail here means "no measured
  gain on this task", not "harmful". The prune thread should weigh that before deleting the Ship loop, which these
  tasks were too small to need.
- Ship's real effect was on house style, not correctness: AssertJ in 3 of 3 runs, through `rules.md`. That is the one
  place the kit text changed the code. A check now enforces it, so the prose is no longer needed for it.
- Ship cost 5 to 15 times more per run and took 5 to 7 times longer, for the same probe score and a lower judge score.
- Failure modes seen (proposed as checks, not prose):
  1. The pilot Ship run ended on a question to a human despite the autonomy note: a `ready.py`-style check that a
     no-human run never ends `blocked`.
  2. The pilot Ship run edited the installed kit (`.agents/`, 4 files, +190/-18): a guard that refuses edits under
     `.agents/` and `.claude/` in a target repo.
  3. Two Ship runs ended asking "open a PR?", the same stop the no-human note covers.
  4. One-line escaped JSON passes the text-block rule: the JSON check on main covers it.

## 5. Files never opened

T1, across 9 runs: 102 of 111 `.md` files in the repo were never opened. T2-A (full pilot transcript): 69 of 85 kit
`.md` files under `.agents/` were never opened. The full lists are in `never-opened.txt`.

## 6. Limits

- The T2 sample is Java 21 / Micronaut 4.10; Ram's stack is Java 25 / Micronaut 5.2.10. A follow-up round should use
  current main and that stack.
- The runs measure f8d3017. Main has since moved the layout (PR 16), added AssertJ and JSON checks (PR 17) and fixed
  skill descriptions (PR 19); paths in this card are f8d3017 paths.
- Memory was enabled in the sessions; several runs called `memory_list` at the start.
- Ram's own blind scores are the second grader; they are added when he has scored. Run labels are kept out of this
  card until then; AssertJ in a diff still hints at the Ship condition.

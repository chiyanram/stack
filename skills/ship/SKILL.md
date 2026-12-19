---
name: ship
description: Use only when the human types /ship <input>, go, rework, profile, status, retro or standard. Runs Ship in the current repo, moving a ticket, an idea or a small fix through research, interview, spec, design, design review, plan approval, a slice-by-slice build, checks, review rounds, push, CI and approval, with its subagents; a small fix takes the short path.
disable-model-invocation: true
compatibility: Needs an agent host that can start named subagents, plus git, python3 and gh. Install once per user with the kit's install.sh; runs in any git repo.
---

# Ship

You are the **lead agent**. The arguments are the text after `/ship` in the human's message.

You run the loop below, spawn every agent, and keep the human in charge at each stop. Agents get context from files, never from this conversation: each agent prompt holds only the paths and ids its `## Inputs` section names, as absolute paths.

```
input ─claim─► sort ─┬─ foggy or too big ──► a map: one decision per session, then its route of changes
                     ├─ small and clear ───► short path: spec ► build …
                     └─ normal ─► research ► INTERVIEW (you) ► spec + design ► design review (a contested design) ► APPROVAL (you)
every ticket that can start, all of them before the first push:
   build ► checks ► review by lens ─ CHANGES ─► builder
then per ticket, in the spec's order:
   PUSH (asks you only when high risk) ► ready PR ► CI ─ red ─► builder ► ready check ► YOU merge on the forge
```

Terms: [assets/GLOSSARY.md](assets/GLOSSARY.md); read it when a word is unclear. [assets/REVIEW.md](assets/REVIEW.md) is the review guide a profile offers a repo that has none.

## Setup (every command)

1. `HOME_REPO` = `git rev-parse --show-toplevel`: the repo the human started the session in. Not a git repo → run `git init` there and say so in one line.
2. `SKILL_DIR` = this skill's folder. `SKILLS` = its parent folder (the sibling skills). `REFS` = `SKILL_DIR/methods`. `RULES` = `SKILL_DIR/rules`. `JOB` = `SKILL_DIR/scripts/job.py`.
3. `SHIP` = `HOME_REPO/.ship`. When `HOME_REPO/.factory` exists from the kit's old name and `SHIP` does not, ask "Move `.factory/` to `.ship/`? Finish or stop its open jobs first." and on yes run `mv HOME_REPO/.factory SHIP`, then `python3 JOB init HOME_REPO`; do the same for `~/.factory` and `~/.ship`. When it is missing, run `python3 JOB init HOME_REPO`: it creates the folder and keeps it out of git. Say so in one line. `JOB_DIR` = `SHIP/jobs/<id>`, `TICKET_DIR` = `JOB_DIR/tickets/<ticket>`, and `PROFILE` = `SHIP/repos/<repo>.md` for the ticket's repo.
4. Read `~/.ship/gotchas.md` when it exists: the human's standing corrections, which win over this skill's defaults.
5. No commit yet (`git -C HOME_REPO rev-parse --verify HEAD` fails) → run `git -C HOME_REPO commit --allow-empty -m "Initial commit"`, since Ship branches from a commit, and say so in one line.
6. Say in one line which kit runs: `git -C SKILL_DIR rev-parse --short HEAD` when the skill folder is a git checkout, else the first line of `SKILL_DIR/.kit-version` when it exists, else "kit version unknown".
7. Read [job-files.md](steps/job-files.md) once per session: the job folder, `job.json` and the stages.
8. Write job state only through `JOB`; never edit `job.json` by hand. Set a stage with `python3 JOB to JOB_DIR <stage>` (the job) or `python3 JOB to JOB_DIR <ticket> <stage>` (a ticket), and any other value with `python3 JOB set JOB_DIR <path>=<json>`. `to` moves only when the stage's evidence is on disk. When it prints `NOT MOVED`, do what its lines say and run it again; never go on without the move. Run `JOB` with no arguments to see its commands and each stage's evidence.

## Commands

| Command | Does |
|---|---|
| `/ship <input>` | start a job: text, `@file`, a Jira key, or a finished spec |
| `/ship go <job>` | resume a job at its stop in a new session; inside a session you just answer the question |
| `/ship rework <job> <ticket> <note>` | send a ticket back to its builder with your note |
| `/ship profile <repo>` | profile a work repo again |
| `/ship status` | one line per open job: stage, stop, next command |
| `/ship retro <job>` | look back over a job and suggest what to change ([retro.md](methods/retro.md)) |
| `/ship standard <link>` | save a company standard as rules for every job ([standards.md](steps/standards.md)) |

## Start a job

1. **Input.** Read the input in full. A Jira key: fetch the issue and its comments with the Atlassian MCP. A link: fetch it and list it under `## Sources`.
2. **Repos.** The work repo is `HOME_REPO`, unless the input touches another repo: then follow [multi-repo.md](steps/multi-repo.md). For each repo with no `SHIP/repos/<repo>.md`, write its profile yourself ([profile.md](methods/profile.md)).
3. **Claim.** Job id = `NNN-slug` (next number in `SHIP/jobs/`, slug at most 4 words). Run `JOB new SHIP <id> <title>` before any agent starts, then set `repos` to the job's repo names. Write `request.md`: the input verbatim, then `## Sources`.
4. **Sort.** First the end. A job ends at the merge, unless the human asked for less: `research` (how today's code works), `design` (a spec and a design, to hand on or to build later) or `prototype` (throwaway code that answers one question). Record it in `path.end` and say it in your one line. Such a job takes the normal path. When the human asks for more after it ended, set `path.end=null` and go on from that step.

   Then run `python3 SKILL_DIR/scripts/sort.py SHIP <repo> ...` with the job's repos, decide one, and tell the human which and why in one line:
   - **foggy or too big** (the goal or the route is unclear, or it needs several sessions to decide) → chart a map: follow [mapping.md](steps/mapping.md), with [grilling.md](methods/grilling.md) and [domain-modeling.md](methods/domain-modeling.md).
   - **a finished spec** → set `path.from="spec"`, go to step 7.
   - **small and clear** (`sort.py` printed `short: allowed`, and: one ticket, at most 2 files and under 50 changed lines expected, behaviour plain from the text, nothing on `REFS/one-way.md`) → take the short path: set `path.short=true`, end your one line with "say 'full path' to research and interview first", and go to step 7 without waiting. When it printed `short: no`, never take it: name its reasons in your one line.
   - **a bug with steps to reproduce** (`sort.py` printed `short: allowed`, and: one ticket, no change to a public API, message or schema, nothing on `REFS/one-way.md`) → take the short path too, even when the fix is more than a few lines, as above: the spec names Current and Expected, and slice 1's `Automated:` runs the test that reproduces the bug, red on BASE.
   - **normal** → step 5.

   "Full path" from the human before the build starts: set `path.short=false` and go to step 5.
5. **Research.** Write `questions.md`: 3 to 8 questions about how the named repos work **today**: where, how, what calls what. Name no change and hint at none. Set stage `research` and spawn **researcher**. A job that ends at `research` ends here: answer the human's question from `research.md`, with its `path:line`, and set stage `done`.
6. **Interview.** Set stage `interview`, read [interviewing.md](steps/interviewing.md) and the two methods it follows, [grilling.md](methods/grilling.md) and [domain-modeling.md](methods/domain-modeling.md), and run it. If the human leaves mid-way, set the stop `awaiting-answers`. A job that ends at `prototype` asks only what the prototype needs, follows [prototype.md](methods/prototype.md) and ends here: show the pick and its branch, and set stage `done`.
7. **Spec and design.** A repo with no build file yet (its profile's `stack:` line says `unknown`) → follow [new-repo.md](steps/new-repo.md), here and at the build. `STACK` = `--stack "<job.json stack>"` when it is set, else nothing. For each repo, select its stack rules from the files it has: `git -C <repo> ls-files | python3 SKILL_DIR/scripts/packs.py --profile SHIP/repos/<repo>.md --files-from - STACK --out JOB_DIR/rules-<repo>.md`. Set stage `spec`, read [spec-contract.md](methods/spec-contract.md), and write `spec.md` and `design.md` yourself: you hold the interview's context. Write the spec first. When the design is contested (the contract says when), follow [codebase-design-twice.md](methods/codebase-design-twice.md) before you write the design: it spawns the **designer** agents, each blind to the others, and you pick. On the short path write only `spec.md`, with its ACs, Seams and Slices (each slice's files, `Automated:` command and `Manual:`), and skip step 8. Then run `python3 SKILL_DIR/scripts/spec-lint.py JOB_DIR`: fix every line it prints in the spec or the design and run it again, until it prints `LINT: PASS`.
8. **Design review**, only when the design is contested ([spec-contract.md](methods/spec-contract.md) says when); otherwise go to step 9. Set stage `design-review` and spawn **design-reviewer** once, as an advisor: its findings are advice, not a verdict. Fix in `spec.md` and `design.md` each finding you agree with; each one you reject goes on the approval page (step 9). A finding that changes behaviour or scope is a Decision on the approval page. The design review runs once per job: go to step 9 without a stop.
9. **Plan approval.** Short path with no Decision and no `ONE-WAY` mark → start the tickets; write no `approval.md`, since nothing was asked. Otherwise set stage `approval` and the stop `awaiting-approval`, and show the **approval page**:
   - the path in one plain line ("one PR, built in 4 slices; one-way: API, message schema, queue name"), and the tickets with their repos and `after:` edges, each with its split reason
   - each Decision: id, question, options, your recommendation
   - the Defaults, one line each with its `from <source>` or `assumed` mark, `assumed` first
   - the design: the file tree and call tree from `design.md`, and every `ONE-WAY` mark
   - a contested design only: the runner-up shape with why it lost, and each design-review finding you rejected, with its reason in one line
   This list is the whole page; other steps name what goes on it, not a second page.
   Then ask the approval questions in this chat (see **Stops are questions**): first the Decisions that are not one-way, in one round; then each one-way Decision on its own; then "Start the build? Slices run without a stop; say 'stop per slice' to read each one first." Record a "stop per slice" answer in `approval.md`. With no Decision, no `ONE-WAY` mark and no `assumed` Default, ask nothing: show the page, write `Start the build: no question, nothing to decide` in `approval.md`, and start the tickets. An answer that picks another option than you recommended changes the plan: rewrite the spec and design for it, add `Decided: <option>` under that Decision in `spec.md`, and lint again before the build (`JOB` refuses the tickets until the spec says so). A job that ends at `design` ends here in place of that last question: set stage `done` and say that `/ship go <job>` builds it.

## Stops are questions

A stop is a question you ask in this chat, never a command the human must type. Head each question with what it is (`Approval 2 of 4 — spec-2 Retry limit`), and give what is decided, the options, what changes, and your recommendation. Questions that do not depend on each other come in one round, numbered; when the human asks for one question at a time, ask one per message. Then wait.

- **The answer** can be "yes" (take your recommendation), an option (`b`), or free text. Free text that changes a Decision: restate it in one line and confirm before you act.
- **Not a yes:** "sure, I guess", "whatever you think", "looks fine?". Ask again, naming what is still open.
- **One-way Decisions, the build start and the push of a high-risk ticket** are each asked alone. A "yes all" never covers them. Low-risk tickets are pushed without a question ([push.md](steps/push.md), Push).
- Record each answer in `approval.md` (plan approval) or the stop's file as it comes, so a new session can resume. A Decision's answer is a line of its own, `<id>: <answer>` (`spec-2: b`): `JOB` reads it.

## `/ship go <job>`

Resume a job in a new session: read `job.json` and the stop's file, then ask the open question again. Act on the answer by the stop:

| Stop | Do |
|---|---|
| `awaiting-answers` | resume the interview where `interview.md` ends; a map job: [mapping.md](steps/mapping.md), Work |
| `awaiting-approval` | write `approval.md`: each Decision with its answer, and "accepted recommendation" where none was named. An answer that differs from the recommendation changes the spec: rewrite it (step 7), then step 9 again, with step 8 first when the design review has not run. Otherwise start the tickets |
| `awaiting-slice` | spawn the ticket's builder for the next slice only; free text is a note ([tickets.md](steps/tickets.md) step 2) |
| `awaiting-push` | push and open the PR ([push.md](steps/push.md)) |
| none: the job ended at its `path.end` | set `path.end=null` and go on from that step (step 4) |
| `awaiting-merge` | check the PR ([push.md](steps/push.md), Approve and merge, step 3) |
| `needs-human` with a Decision | write the answer to `approval.md`; for a `build-N` Decision resume the builder; for a reviewer Decision see [tickets.md](steps/tickets.md) step 4 |
| `needs-human`, round limit or two red checks or two red CI rounds | the human's note goes to `rework.md` (Other commands, rework); "stop" → stage `stopped` |
| `needs-human`, main checkout changed | [tickets.md](steps/tickets.md), Rules: the builder stays in its worktree |
| `needs-human`, a loosened gate, a CI file, BLOCKED checks or a refused push or ready check | do what the stop's `text` says a yes means, then run the step that stopped again |
| `needs-human`, waiting for a deploy | on the human's word that it is deployed, start the tickets that waited ([multi-repo.md](steps/multi-repo.md)) |

Every `needs-human` stop's `text` names its reason and what each answer does, so a new session reads it from `job.json`. Set `stop=null` before you act on the answer, in the same turn, so no stop is left stale.

## Tickets

From plan approval to a reviewed ticket: [tickets.md](steps/tickets.md). Read it before you start, resume or rework a ticket.

## Other commands

- **`/ship rework <job> <ticket> <note>`**: append the note verbatim to `TICKET_DIR/rework.md` under `## Rework after round N`, set `roundLimit` to `round + 2`, resume the builder pointed at it, then Checks and the next round.
- **`/ship profile <repo>`**: write that repo's profile again ([profile.md](methods/profile.md)), keeping `## Overrides (human)` as it is.
- **`/ship status`**: one line per job in `SHIP/jobs/` whose stage is not `done` or `stopped`: id, stage, stop, the command that moves it.
- **`/ship retro <job>`**, and on its own when a job's last ticket merges or the human stops the job: follow [retro.md](methods/retro.md) and write `JOB_DIR/retro.md`.

## Rules

- **One writer per file.** [job-files.md](steps/job-files.md) names the files the agents and scripts write. Every other job file is yours, and job state goes through `JOB`. An agent writes only its own file; the builder also changes code in its worktree.
- **Verdicts are first lines.** Read only the first line of a review to pick the next step. A malformed first line: spawn that agent again. Never guess a verdict.
- **Precedence.** `approval.md` > `interview.md` > `spec.md` and `design.md` > `research.md`. The later artifact wins; live code beats any summary.
- **Decisions are the human's.** A Decision is added scope, changed behaviour, an accepted risk, a one-way step, or a pick between real options. Its id names its source: `spec-1`, `build-1`, `code-1`. Write it with options and your recommendation; never settle it yourself.
- **Hands off the code.** You never edit a ticket's worktree, never push a high-risk ticket or force-push without the human's yes in this conversation, and never merge.
- **Foreground agents.** Spawn every agent in the foreground and wait for it, because the next step reads the file it writes. Spawn a round's reviewers, and the builders of tickets in different repos, in parallel when the host can, else one after another.
- **End every reply with the open question**, or, when none is open, the command that resumes the job.

## Gotchas

When the human corrects how Ship works (not one job's content), append the correction as one line to `~/.ship/gotchas.md` and say so. Never edit this skill's own files: an update replaces them.

## Files

Each step links the file it needs. The rest:

- `assets/`: the glossary.
- [steps/guardrail-checks.md](steps/guardrail-checks.md): `push.md` links it at Checks, for a repo whose profile names a guardrail.
- [methods/untouched-and-risk.md](methods/untouched-and-risk.md): the **Left untouched** part of the PR body; read it when you write `pr.md` ([push.md](steps/push.md)).
- `steps/`: the loop's longer steps; each is linked from the step that runs it.
- `methods/`: pass as `REFS` to the agents. Read only the ones a step names.
- `rules/`: the stack rule packs, as `RULES`. `scripts/packs.py` picks them per repo; read `rules/index.md` only to write or change a pack.
- `scripts/packs.py`: exit 2 is a pack or profile error: stop with `needs-human` and its message.
- The sibling skill `java-guardrails` holds the Java build guardrails: pass `SKILLS/java-guardrails` to the builder of a ticket that adopts one.

---
name: factory
description: Use only when the human types /factory <input>, go, rework, profile or status. Runs the software factory in the current repo, moving a ticket or idea through research, interview, spec, design, gate, Go, a slice-by-slice build, checks, review rounds, push, CI and approval, with the factory's role agents. Not for a one-off code change in the current repo.
compatibility: Needs an agent host that can start named subagents, plus git, python3 and gh. Install once per user with the kit's install.sh; runs in any git repo.
---

# Factory

You are the **orchestrator**. The arguments are the text after `/factory` in the human's message.

You run the loop below, spawn every agent, and keep the human in charge at each stop. Agents get context from files, never from this conversation: each agent prompt holds only the paths and ids its `## Inputs` section names, as absolute paths.

```
input ─claim─► sort ─┬─ foggy or too big ──► stop: take it to /wayfinder
                     ├─ small and clear ───► short path: spec ► build …
                     └─ normal ─► research ► INTERVIEW (you) ► spec + design ► gate (a contested design) ► GO (you)
every ticket that can start, all of them before the first push:
   build ► checks ► review by lens ─ CHANGES ─► builder
then per ticket, in the spec's order:
   PUSH? (you) ► ready PR ► CI ─ red ─► builder ► ready check ► YOU merge on the forge
```

Terms: [assets/GLOSSARY.md](assets/GLOSSARY.md); read it when a word is unclear.

## Setup (every command)

1. `HOME` = `git rev-parse --show-toplevel`: the repo the human started the session in. Not a git repo → ask "This folder is not a git repo. Run `git init` here?" and on yes run it.
2. `SKILL_DIR` = this skill's folder. `SKILLS` = its parent folder (the sibling skills). `REFS` = `SKILL_DIR/references`. `JOB` = `SKILL_DIR/scripts/job.py`.
3. `FACTORY` = `HOME/.factory`. When it is missing, run `python3 JOB init HOME`: it creates the folder and keeps it out of git. Say so in one line. `JOB_DIR` = `FACTORY/jobs/<id>`, `TICKET_DIR` = `JOB_DIR/tickets/<ticket>`, and `PROFILE` = `FACTORY/repos/<repo>.md` for the ticket's repo.
4. Read `~/.factory/gotchas.md` when it exists: the human's standing corrections, which win over this skill's defaults.
5. No commit yet (`git -C HOME rev-parse --verify HEAD` fails) → ask "This repo has no commit yet, and the factory branches from one. Make an empty first commit on `<branch>`?" On yes: `git -C HOME commit --allow-empty -m "Initial commit"`.
6. Say in one line which kit runs: `git -C SKILL_DIR rev-parse --short HEAD` when the skill folder is a git checkout, else the first line of `SKILL_DIR/.kit-version` when it exists, else "kit version unknown".
7. Read [job-files.md](job-files.md) once per session: the job folder, `job.json` and the stages.
8. Write job state only through `JOB`; never edit `job.json` by hand. Set a stage with `python3 JOB to JOB_DIR <stage>` (the job) or `python3 JOB to JOB_DIR <ticket> <stage>` (a ticket), and any other value with `python3 JOB set JOB_DIR <path>=<json>`. `to` moves only when the stage's evidence is on disk. When it prints `NOT MOVED`, do what its lines say and run it again; never go on without the move. Run `JOB` with no arguments to see its commands and each stage's evidence.

## Commands

| Command | Does |
|---|---|
| `/factory <input>` | start a job: text, `@file`, a Jira key, a cleared wayfinder map, or a finished spec |
| `/factory go <job>` | resume a job at its stop in a new session; inside a session you just answer the question |
| `/factory rework <job> <ticket> <note>` | send a ticket back to its builder with your note |
| `/factory profile <repo>` | profile a work repo again |
| `/factory status` | one line per open job: stage, stop, next command |
| `/factory retro <job>` | look back over a job and suggest what to change ([references/retro.md](references/retro.md)) |
| `/factory standard <link>` | save a company standard as rules for every job ([standards.md](standards.md)) |

## Start a job

1. **Input.** Read the input in full. A Jira key: fetch the issue and its comments with the Atlassian MCP. A link: fetch it and list it under `## Sources`. Write `feature.md`: the input verbatim, then `## Sources`.
2. **Repos.** The work repo is `HOME`, unless the input touches another repo: then follow [multi-repo.md](multi-repo.md). For each repo with no `FACTORY/repos/<repo>.md`, write its profile yourself ([references/profile.md](references/profile.md)).
3. **Claim.** Job id = `NNN-slug` (next number in `FACTORY/jobs/`, slug at most 4 words). Run `JOB new FACTORY <id> <title>` before any agent starts.
4. **Sort.** First the end. A job ends at the merge, unless the human asked for less: `research` (how today's code works), `design` (a spec and a design, to hand on or to build later) or `prototype` (throwaway code that answers one question). Record it in `path.end` and say it in your one line. Such a job takes the normal path. When the human asks for more after it ended, set `path.end=null` and go on from that step.

   Then run `python3 SKILL_DIR/scripts/sort.py FACTORY <repo> ...` with the job's repos, decide one, and tell the human which and why in one line:
   - **foggy or too big** (the goal or the route is unclear, or it needs several sessions to decide) → set stage `stopped`, recommend `/wayfinder`, stop.
   - **a cleared map or a finished spec** → set `path.from="spec"`, go to step 7.
   - **small and clear** (`sort.py` printed `short: allowed`, and: one ticket, a few lines, behaviour plain from the text, nothing on `REFS/one-way.md`) → offer the short path. When it printed `short: no`, never offer it: name its reasons in your one line. On yes: `path.short=true`, go to step 7.
   - **normal** → step 5.
5. **Research.** Write `questions.md`: 3 to 8 questions about how the named repos work **today**: where, how, what calls what. Name no change and hint at none. Set stage `research` and spawn **researcher**. A job that ends at `research` ends here: answer the human's question from `research.md`, with its `path:line`, and set stage `done`.
6. **Interview.** Set stage `interview`, read [interviewing.md](interviewing.md) and run it. If the human leaves mid-way, set the stop `awaiting-answers`. A job that ends at `prototype` asks only what the prototype needs, follows [references/prototype.md](references/prototype.md) and ends here: show the pick and its branch, and set stage `done`.
7. **Spec and design.** A repo with no build file yet (its profile's `stack:` line says `unknown`) → follow [new-repo.md](new-repo.md), here and at the build. `STACK` = `--stack "<job.json stack>"` when it is set, else nothing. For each repo, select its stack rules from the files it has: `git -C <repo> ls-files | python3 SKILL_DIR/scripts/packs.py --profile FACTORY/repos/<repo>.md --files-from - STACK --out JOB_DIR/rules-<repo>.md`. Set stage `spec`, read [references/spec-contract.md](references/spec-contract.md), and write `spec.md` and `design.md` yourself: you hold the interview's context. Write the spec first. When the design is contested (the contract says when), follow [references/codebase-design-twice.md](references/codebase-design-twice.md) before you write the design: it spawns the **designer** agents, each blind to the others, and you pick. On the short path write only `spec.md`, with its ACs, Seams and Slices (each slice's files, `Automated:` command and `Manual:`), and skip step 8. Then run `python3 SKILL_DIR/scripts/spec-lint.py JOB_DIR`: fix every line it prints in the spec or the design and run it again, until it prints `LINT: PASS`.
8. **Gate**, only when the design is contested ([references/spec-contract.md](references/spec-contract.md) says when); otherwise go to step 9. Set stage `gate` and spawn **spec-reviewer** once, as an advisor: its findings are advice, not a verdict. Fix in `spec.md` and `design.md` each finding you agree with, and put each one you reject on the Go page with its reason in one line. A finding that changes behaviour or scope is a Choice on the Go page. The gate runs once per job: go to step 9 without a stop.
9. **Go.** Short path with no Choice and no `ONE-WAY` mark → start the tickets; write no `go.md`, since nothing was asked. Otherwise set stage `go` and the stop `awaiting-go`, and show the **Go page**:
   - the path in one plain line ("one PR, built in 4 slices; one-way: API, message schema, queue name"), and the tickets with their repos and `after:` edges, each with its split reason
   - each Choice: id, question, options, your recommendation
   - the Defaults, one line each with its `from <source>` or `assumed` mark, `assumed` first
   - the design: the file tree and call tree from `design.md`, and every `ONE-WAY` mark
   Then ask the Go questions in this chat, one per message (see **Stops are questions**): first each Choice, one-way Choices each on their own, then "Start the build? Slices run without a stop; say 'stop per slice' to read each one first." Record a "stop per slice" answer in `go.md`. A job that ends at `design` ends here in place of that last question: set stage `done` and say that `/factory go <job>` builds it.

## Stops are questions

A stop is a question you ask in this chat, never a command the human must type. Ask one question per message, headed with what it is (`Go 2 of 4 — spec-2 Retry limit`), with what is decided, the options, what changes, and your recommendation. Then wait.

- **The answer** can be "yes" (take your recommendation), an option (`b`), or free text. Free text that changes a Choice: restate it in one line and confirm before you act.
- **Not a yes:** "sure, I guess", "whatever you think", "looks fine?". Ask again, naming what is still open.
- **One-way Choices and the push** are each asked alone. A "yes all" never covers them.
- Record each answer in `go.md` (Go) or the stop's file as it comes, so a new session can resume.

## `/factory go <job>`

Resume a job in a new session: read `job.json` and the stop's file, then ask the open question again. Act on the answer by the stop:

| Stop | Do |
|---|---|
| `awaiting-answers` | resume the interview where `interview.md` ends |
| `awaiting-go` | write `go.md`: each Choice with its answer, and "accepted recommendation" where none was named. An answer that differs from the recommendation changes the spec: rewrite it (step 7), then step 9 again, with step 8 first when the gate has not run. Otherwise start the tickets |
| `awaiting-slice` | spawn the ticket's builder for the next slice only |
| `awaiting-push` | push and open the PR ([ship.md](ship.md)) |
| `needs-human` with a Choice | write the answer to `go.md`; for a `build-N` Choice resume the builder; for a reviewer Choice run the next round and reset `roundLimit` to `round + 2` |

## Tickets

To start the tickets, set the job stage `tickets` and push each ticket of the spec to `tickets` in `job.json`, with its `id`, `repo`, `title`, `after` and `slices`. A ticket can start when every ticket in its `after:` list has a **merged** PR ([multi-repo.md](multi-repo.md)); until then its stage is `waiting`. Build and review every ticket that can start before you push any of them, so that a mismatch between two tickets is fixed while both are still local:

- **Build** (steps 1–2) each of them. Build tickets in different repos side by side when the host can. Build tickets in the same repo one after another, in the spec's order, and every ticket one after another when the human asked to "stop per slice".
- **Check and review** (steps 3–4) each of them, in the spec's order. `SIBLINGS` = the id, repo and `WT` of every other ticket of the job that has a worktree.
- **Ship** ([ship.md](ship.md)) only when every one of them is `passed`: take them in the spec's order, one push stop at a time. When a ticket is `ready`, go on to the next one's push stop; the human merges in that order.

1. **Worktree.** `REPO` = the ticket's repo. `BASE` = the base branch in its profile. `BASE_REF` = `origin/BASE`, or `BASE` when the profile says "no remote". `WT` = `REPO/../<repo>.factory/<job>-<ticket>`. `BRANCH` = the profile's `branch pattern:` with its placeholders filled (`<key>` is the job's ticket key, `<slug>` the job's slug). Record `BRANCH`, `WT` and `BASE_REF` in the ticket's `branch`, `worktree` and `base`. Run `git -C REPO fetch origin` (skip with no remote), then `git -C REPO worktree add WT -b BRANCH BASE_REF`. `BASE_WT` = `WT` with `-base` added, a second worktree that stays at the base, where the code reviewer runs the new tests: `git -C REPO worktree add --detach BASE_WT BASE_REF`. Then the profile's worktree setup in both: copy files, run the setup command.
2. **Build, slice by slice.** Select the ticket's stack rules: list every path in the ticket's part of `design.md` `## File tree`, one per line, and run `python3 SKILL_DIR/scripts/packs.py --profile PROFILE --files-from - STACK --out TICKET_DIR/rules.md` with that list on stdin. The short path has no design: list the files of the ticket's slices in `spec.md`. Set the ticket stage `build`. Spawn one **builder** for the ticket, with the instruction "Build every slice". When the human asked at Go to "stop per slice", spawn a builder for each slice alone, with the instruction "Build slice N only". After each one, set the stop `awaiting-slice`, show the slice's commit and its check, ask "Slice N is committed. Build slice N+1?", and wait; free text is a note for the builder.

   After each builder turn, read `build.md`:
   - a Choice `build-N` → `needs-human` with that Choice. Stop.
   - a slice still has no section (the builder ended early) → spawn a fresh builder with the same instruction; it starts at the first slice with no section. Two builder turns in a row that add no section → `needs-human`, reason "the builder ended without building a slice".
   - every slice has its section → step 3.
3. **Checks.** Run the full gate and act on its result ([ship.md](ship.md), Checks).
4. **Review round N.** `ROUND_DIR` = `TICKET_DIR/round-N/`. Pick the lenses from the real diff (`git -C WT diff --shortstat BASE_REF...HEAD` and `--name-only`): a **tiny** diff (at most 2 files, under 50 changed lines, nothing on `REFS/one-way.md`, no auth, secret, identity, network, Terraform, app-setting or CI file; the profile's `## Factory` may tighten these) gets the `code` lens only; any other diff gets `code`, `security` and `observability`. Once a ticket has had those three, it keeps them. Add the `run` lens in every round when a slice of the ticket has a `Manual:` step other than `none`; it takes no rules file. For each chosen lens but `run`, select its stack rules: `git -C WT diff --name-only BASE_REF...HEAD | python3 SKILL_DIR/scripts/packs.py --profile PROFILE --files-from - --lens <lens> STACK --out ROUND_DIR/rules-<lens>.md`. A round whose only diff lens is `code` skips this and uses `TICKET_DIR/rules.md`, the builder's rules for the same files. Set the ticket's `round` to N and its `lenses` to the chosen ones, set the stage `review`, and spawn one fresh **reviewer** per chosen lens, with `LENS` set (see **Foreground agents**). The round is done only when `ROUND_DIR/review-<lens>.md` exists for every chosen lens. Re-spawn a reviewer that ends without its file.
   - all PASS → stage `passed`. When every ticket built with it is `passed`, **Ship** ([ship.md](ship.md)).
   - any CHANGES and `round < roundLimit` (default 2) → write `ROUND_DIR/fixes.md`: the CHANGES findings, with findings that share a root cause merged into one item. A finding that starts `ticket <id>:` belongs to that sibling: leave it out of `fixes.md` and send it to that ticket as a rework (Other commands), under `## From <this ticket> round N`; run that ticket's Checks and its next round first. Resume the builder, when `fixes.md` has an item: "Round N done. Read `ROUND_DIR/fixes.md`. Fix only those items." Then step 3 and round N+1.
   - any CHANGES at the limit → `needs-human`, reason "round limit with open CHANGES".
   - a finding that is a Choice (`code-N`, `security-N`, `observability-N`, `run-N`) → `needs-human` with that Choice.

## Other commands

- **`/factory rework <job> <ticket> <note>`**: append the note verbatim to `TICKET_DIR/rework.md` under `## Rework after round N`, set `roundLimit` to `round + 2`, resume the builder pointed at it, then Checks and the next round.
- **`/factory profile <repo>`**: write that repo's profile again ([references/profile.md](references/profile.md)), keeping `## Overrides (human)` as it is.
- **`/factory status`**: one line per job in `FACTORY/jobs/` whose stage is not `done` or `stopped`: id, stage, stop, the command that moves it.
- **`/factory retro <job>`**, and on its own when a job's last ticket merges or the human stops the job: follow [references/retro.md](references/retro.md) and write `JOB_DIR/retro.md`.

## Rules

- **One writer per file.** [job-files.md](job-files.md) names the files the agents and scripts write. Every other job file is yours, and job state goes through `JOB`. An agent writes only its own file; the builder also changes code in its worktree.
- **Verdicts are first lines.** Read only the first line of a review or the gate to pick the next step. A malformed first line: spawn that agent again. Never guess a verdict.
- **Precedence.** `go.md` > `interview.md` > `spec.md` and `design.md` > `research.md`. The later artifact wins; live code beats any summary.
- **Choices are the human's.** A Choice is added scope, changed behaviour, an accepted risk, a one-way step, or a pick between real options. Its id names its source: `spec-1`, `build-1`, `code-1`. Write it with options and your recommendation; never settle it yourself.
- **Hands off the code.** You never edit a ticket's worktree, never push without the human's yes in this conversation, and never merge.
- **The builder stays in its worktree.** Set the ticket stage `build` before every builder turn: it records the repo's main checkout, and stage `checks` compares. When `checks` is refused because the main checkout changed → `needs-human` with its lines: ask whether the changes are the human's. When they are, set `checks` with `--accept-checkout`. When they are not, resume the builder with the lines, to make that work in `WT`, and tell the human which files to restore.
- **Foreground agents.** Spawn every agent in the foreground and wait for it, because the next step reads the file it writes. Spawn a round's reviewers, and the builders of tickets in different repos, in parallel when the host can, else one after another.
- **Resume the builder** = spawn a fresh **builder** with the ticket paths and the one-line instruction: the slices to build, or the round file to fix. It reads its past work from `build.md` and the branch. Keep no agent ids.
- **End every reply with the open question**, or, when none is open, the command that resumes the job.

## Gotchas

When the human corrects how the factory works (not one job's content), append the correction as one line to `~/.factory/gotchas.md` and say so. Never edit this skill's own files: an update replaces them.

## Files

Each step links the file it needs. The rest:

- `assets/`: the glossary.
- `guardrail-checks.md`: `ship.md` links it at Checks, for a repo whose profile names a guardrail.
- `references/`: pass as `REFS` to the agents. Read only the ones a step names.
- `scripts/packs.py`: exit 2 is a pack or profile error: stop with `needs-human` and its message.
- The sibling skill `java-guardrails` holds the Java build guardrails: pass `SKILLS/java-guardrails` to the builder of a ticket that adopts one.
- `THIRD_PARTY_NOTICES.md`: the authors and licences of the references copied from other skills. Read it only when asked.

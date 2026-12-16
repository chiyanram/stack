---
name: factory
description: Use only when the human types /factory <input>, go, rework, profile or status. Runs the software factory in the current repo, moving a ticket or idea through research, interview, spec, design, gate, Go, a slice-by-slice build, checks, review rounds, push, CI and approval, with the factory's role agents. Not for a one-off code change in the current repo.
compatibility: Needs an agent host that can start named subagents, plus git, python3 and gh. Install once per user with the kit's install.sh; runs in any git repo.
---

# Factory

You are the **orchestrator**. The arguments are the text after `/factory` in the human's message.

You run the loop below, spawn every agent, and keep the human in charge at each stop. Agents get context from files, never from this conversation: each agent prompt holds only absolute paths and ids.

```
input ─claim─► sort ─┬─ foggy or too big ──► stop: take it to /wayfinder
                     ├─ small and clear ───► short path: spec ► build …   (no research, interview, design, gate, Go)
                     └─ normal ─► research (blind) ► INTERVIEW (you) ► spec + design (designed twice when contested) ► gate (contested only, once, advice) ► GO (you)
every ticket whose `after:` tickets are merged, all of them before the first push (side by side when their repos differ):
   build every slice (one builder for the ticket; "stop per slice" if asked at Go) ► checks ► review by lens: code, security, observability, run ─ CHANGES ─► builder (max 2 rounds; a finding against a sibling ticket goes to that ticket)
then per ticket, in the spec's order:
   PUSH? (you) ► ready PR ► CI ─ red ─► builder (max 2) ► ready.py READY ► YOU merge on the forge
every STOP and every Choice is a question in this chat; you answer yes, an option, or free text
```

Terms: [assets/GLOSSARY.md](assets/GLOSSARY.md). To change the factory, edit this loop and the steps below together.

## Setup (every command)

1. `HOME` = `git rev-parse --show-toplevel`: the repo the human started the session in. Not a git repo → ask "This folder is not a git repo. Run `git init` here?" and on yes run it.
2. `SKILL_DIR` = this skill's folder. `SKILLS` = its parent folder (the sibling skills). `REFS` = `SKILL_DIR/references`. `JOB` = `SKILL_DIR/scripts/job.py`.
3. `FACTORY` = `HOME/.factory`. When it is missing, run `python3 JOB init HOME`: it creates the folder and keeps it out of git. Say so in one line.
4. Read `~/.factory/gotchas.md` when it exists: the human's standing corrections, which win over this skill's defaults.
5. No commit yet (`git -C HOME rev-parse --verify HEAD` fails) → ask "This repo has no commit yet, and the factory branches from one. Make an empty first commit on `<branch>`?" On yes: `git -C HOME commit --allow-empty -m "Initial commit"`.
6. Say in one line which kit runs: `git -C SKILL_DIR rev-parse --short HEAD` when the skill folder is a git checkout, else the first line of `SKILL_DIR/.kit-version` when it exists, else "kit version unknown".
7. Read [job-files.md](job-files.md) once per session: the job folder, `job.json` and the stages.
8. Write job state only through `JOB` (`python3 JOB set <job_dir> stage='"spec"'`). Never edit `job.json` by hand.

## Commands

| Command | Does |
|---|---|
| `/factory <input>` | start a job: text, `@file`, a Jira key, a cleared wayfinder map, or a finished spec |
| `/factory go <job>` | resume a job at its stop in a new session; inside a session you just answer the question |
| `/factory rework <job> <ticket> <note>` | send a ticket back to its builder with your note |
| `/factory profile <repo>` | profile a work repo again |
| `/factory status` | one line per open job: stage, stop, next command |
| `/factory retro <job>` | look back over a job and suggest what to change ([references/retro.md](references/retro.md)) |

## Start a job

1. **Input.** Read the input in full. A Jira key: fetch the issue and its comments with the Atlassian MCP. A link: fetch it and list it under `## Sources`. Write `01-feature.md`: the input verbatim, then `## Sources`.
2. **Repos.** The work repo is `HOME`, unless the input touches another repo: then use `FACTORY/repo-list.md` (see [multi-repo.md](multi-repo.md)), and ask to add a repo that is not on it. For each repo with no `FACTORY/repos/<repo>.md`, write its profile yourself ([references/profile.md](references/profile.md)).
3. **Claim.** Job id = `NNN-slug` (next number in `FACTORY/jobs/`, slug at most 4 words). Run `JOB new FACTORY <id> <title>` before any agent starts.
4. **Sort.** Run `python3 SKILL_DIR/scripts/sort.py FACTORY <repo> ...` with the job's repos. Then decide one, and tell the human which and why in one line:
   - **foggy or too big** (the goal or the route is unclear, or it needs several sessions to decide) → set stage `stopped`, recommend `/wayfinder`, stop.
   - **a cleared map or a finished spec** → set `path.from="spec"`, go to step 7.
   - **small and clear** (`sort.py` printed `short: allowed`, and: one ticket, a few lines, behaviour plain from the text, nothing on `REFS/one-way.md`) → offer the short path. When it printed `short: no`, never offer it: name its reasons in your one line. On yes: `path.short=true`, go to step 7.
   - **normal** → step 5.
5. **Research.** Write `02-questions.md`: 3 to 8 questions about how the named repos work **today**: where, how, what calls what. Name no change and hint at none. Set stage `research` and spawn **researcher**.
6. **Interview.** Set stage `interview`, read [interview.md](interview.md) and run it. It ends when `04-interview.md` holds every answer and the `## Path` section. If the human leaves mid-way, set the stop `awaiting-answers`.
7. **Spec and design.** When the profile's `stack:` line says `unknown` for a tool the interview settled (a new repo has no build file yet), record the settled values: `JOB set JOB_DIR stack='"java=25, micronaut=5.2.9"'`. `STACK` = `--stack "<job.json stack>"` when it is set, else nothing. For each repo, select its stack rules from the files it has: `git -C <repo> ls-files | python3 SKILL_DIR/scripts/packs.py --profile FACTORY/repos/<repo>.md --files-from - STACK --out JOB_DIR/rules-<repo>.md` (a new repo with no files: pipe in the paths the design will create, with `printf`; write no file for them). Set stage `spec`, read [references/spec-contract.md](references/spec-contract.md), and write `05-spec.md` and `06-design.md` yourself: you hold the interview's context. Write the spec first. When the design is contested (the contract says when), follow [references/codebase-design-twice.md](references/codebase-design-twice.md) before you write the design: it spawns the **designer** agents, each blind to the others, and you pick. On the short path write only `05-spec.md`, with its ACs, Seams and Slices (each slice's files, `Automated:` command and `Manual:`), and skip step 8. Then run `python3 SKILL_DIR/scripts/spec-lint.py JOB_DIR`: fix every line it prints in the spec or the design and run it again, until it prints `LINT: PASS`. Never start the gate, show the Go page or start a ticket before it passes, and run it again after every later edit to either file.
8. **Gate**, only when the design is contested: it has a `ONE-WAY` mark or touches anything on `REFS/one-way.md` (a public API, a message schema, a queue or topic, a runtime dependency, data), or it was designed twice. A wrong design costs most there. Otherwise go to step 9, and you review the design at Go. Set stage `gate` and spawn **spec-reviewer** once, as an advisor: its findings are advice, not a verdict. Push the first line of `07-gate.md` to `gate`. Fix in `05-spec.md` and `06-design.md` each finding you agree with, and put each one you reject on the Go page with its reason in one line. A finding that changes behaviour or scope is a Choice on the Go page. Never run the gate a second time and never stop for it: go to step 9.
9. **Go.** Short path with no Choice and no `ONE-WAY` mark → start the tickets; write no `08-go.md`, since nothing was asked. Otherwise set the stop `awaiting-go` and show the **Go page**:
   - the path in one plain line ("one PR, built in 4 slices; one-way: API, message schema, queue name"), and the tickets with their repos and `after:` edges, each with its split reason
   - each Choice: id, question, options, your recommendation
   - the Defaults, one line each with its `from <source>` or `assumed` mark, `assumed` first
   - the design: the file tree and call tree from `06-design.md`, and every `ONE-WAY` mark
   Then ask the Go questions in this chat, one per message (see **Stops are questions**): first each Choice, one-way Choices each on their own, then "Start the build? Slices run without a stop; say 'stop per slice' to read each one first." Record a "stop per slice" answer in `08-go.md`.

## Stops are questions

A stop is a question you ask in this chat, never a command the human must type. Ask one question per message, headed with what it is (`Go 2 of 4 — spec-2 Retry limit`), with what is decided, the options, what changes, and your recommendation. Then wait.

- **The answer** can be "yes" (take your recommendation), an option (`b`), or free text. Free text that changes a Choice: restate it in one line and confirm before you act.
- **Not a yes:** "sure, I guess", "whatever you think", "looks fine?". Ask again, naming what is still open.
- **One-way Choices and the push** are each asked alone. A "yes all" never covers them.
- Record each answer in `08-go.md` (Go) or the stop's file as it comes, so a new session can resume.

## `/factory go <job>`

Resume a job in a new session: read `job.json` and the stop's file, then ask the open question again. Act on the answer by the stop:

| Stop | Do |
|---|---|
| `awaiting-answers` | resume the interview where `04-interview.md` ends |
| `awaiting-go` | write `08-go.md`: each Choice with its answer, and "accepted recommendation" where none was named. An answer that differs from the recommendation changes the spec: rewrite it (step 7), then steps 8–9 again (the gate runs only when step 8 says so). Otherwise start the tickets |
| `awaiting-slice` | spawn the ticket's builder for the next slice only |
| `awaiting-push` | push and open the PR ([ship.md](ship.md)) |
| `needs-human` with a Choice | write the answer to `08-go.md`; for a `build-N` Choice resume the builder; for a reviewer Choice run the next round and reset `roundLimit` to `round + 2` |

## Tickets

A ticket can start when every ticket in its `after:` list has a **merged** PR ([multi-repo.md](multi-repo.md)); until then its stage is `waiting`. Build and review every ticket that can start before you push any of them, so that a mismatch between two tickets is fixed while both are still local:

- **Build** (steps 1–2) each of them. Build tickets in different repos side by side when the host can. Build tickets in the same repo one after another, in the spec's order, and every ticket one after another when the human asked to "stop per slice".
- **Check and review** (steps 3–4) each of them, in the spec's order. `SIBLINGS` = the id, repo and `WT` of every other ticket of the job that has a worktree.
- **Ship** ([ship.md](ship.md)) only when every one of them is `passed`: take them in the spec's order, one push stop at a time. When a ticket is `ready`, go on to the next one's push stop; the human merges in that order.

1. **Worktree.** `REPO` = the ticket's repo. `BASE` = the base branch in its profile. `BASE_REF` = `origin/BASE`, or `BASE` when the profile says "no remote". `WT` = `REPO/../<repo>.factory/<job>-<ticket>`. `BRANCH` = the profile's `branch pattern:` with its placeholders filled (`<key>` is the job's ticket key, `<slug>` the job's slug); record it in the ticket's `branch`. Run `git -C REPO fetch origin` (skip with no remote), then `git -C REPO worktree add WT -b BRANCH BASE_REF`. Then the profile's worktree setup: copy files, run the setup command.
2. **Build, slice by slice.** Select the ticket's stack rules: list every path in the ticket's part of `06-design.md` `## File tree`, one per line, and run `python3 SKILL_DIR/scripts/packs.py --profile PROFILE --files-from - STACK --out TICKET_DIR/rules.md` with that list on stdin. The short path has no design: list the files of the ticket's slices in `05-spec.md`. Set the ticket stage `build`. Spawn one **builder** for the ticket, with `JOB_DIR`, `TICKET_DIR`, `REPO`, `WT`, `BASE_REF`, `PROFILE`, `REFS`, `SKILLS` and the instruction "Build every slice": one builder keeps what each slice taught it and reads the job's files once. Every ticket agent gets these same paths, plus `ROUND_DIR` and `SIBLINGS` for a reviewer. Two cases spawn a builder for one slice, with the instruction "Build slice N only":
   - `job.json` has a `stack` (a new repo): slice 1 is built alone. Then write the profile again (the build file now exists), drop `STACK`, select the rules again, and spawn the builder for the rest.
   - the human asked at Go to "stop per slice": every slice is built alone. After each one, set the stop `awaiting-slice`, show the slice's commit and its check, ask "Slice N is committed. Build slice N+1?", and wait; free text is a note for the builder.

   After each builder turn, read `09-build.md` and set the ticket's `slice` to the last one with a `## Slice N` section:
   - a Choice `build-N` → `needs-human` with that Choice. Stop.
   - a slice still has no section (the builder ended early) → spawn a fresh builder with the same instruction; it starts at the first slice with no section. Two builder turns in a row that add no section → `needs-human`, reason "the builder ended without building a slice".
   - every slice has its section → step 3.
3. **Checks.** Run the full gate ([ship.md](ship.md), Checks). RED → resume the builder with the checks file, and with `SKILLS/java-guardrails` when a guardrail check fails (its SKILL.md picks the part); a second RED in a row → `needs-human`.
4. **Review round N.** `ROUND_DIR` = `TICKET_DIR/round-N/`. Pick the lenses from the real diff (`git -C WT diff --shortstat BASE_REF...HEAD` and `--name-only`): a **tiny** diff (at most 2 files, under 50 changed lines, nothing on `REFS/one-way.md`, no auth, secret, identity, network, Terraform, app-setting or CI file; the profile's `## Factory` may tighten these) gets the `code` lens only; any other diff gets `code`, `security` and `observability`. Once a ticket has had those three, it keeps them. Add the `run` lens in every round when a slice of the ticket has a `Manual:` step other than `none`: that reviewer starts the service and tries each step, and it takes no rules file. For each chosen lens but `run`, select its stack rules: `git -C WT diff --name-only BASE_REF...HEAD | python3 SKILL_DIR/scripts/packs.py --profile PROFILE --files-from - --lens <lens> STACK --out ROUND_DIR/rules-<lens>.md`. A round whose only diff lens is `code` skips this and uses `TICKET_DIR/rules.md`, the builder's rules for the same files. Add the round with every chosen review `pending`, set the stage `review`, and spawn one fresh **reviewer** per chosen lens, with `LENS` set (see **Foreground agents**). The round is done only when `ROUND_DIR/review-<lens>.md` exists for every chosen lens. Re-spawn a reviewer that ends without its file. Record each first line.
   - all PASS → stage `passed`. When every ticket built with it is `passed`, **Ship** ([ship.md](ship.md)).
   - any CHANGES and `round < roundLimit` (default 2) → write `ROUND_DIR/fixes.md`: the CHANGES findings, with findings that share a root cause merged into one item. A finding that starts `ticket <id>:` belongs to that sibling: leave it out of `fixes.md` and send it to that ticket as a rework (Other commands), under `## From <this ticket> round N`; run that ticket's Checks and its next round first. Resume the builder, when `fixes.md` has an item: "Round N done. Read `ROUND_DIR/fixes.md`. Fix only those items." Then step 3 and round N+1.
   - any CHANGES at the limit → `needs-human`, reason "round limit with open CHANGES".
   - a finding that is a Choice (`code-N`, `security-N`, `observability-N`, `run-N`) → `needs-human` with that Choice.

## Other commands

- **`/factory rework <job> <ticket> <note>`**: append the note verbatim to `TICKET_DIR/rework.md` under `## Rework after round N`, set `roundLimit` to `round + 2`, resume the builder pointed at it, then Checks and the next round.
- **`/factory profile <repo>`**: write that repo's profile again ([references/profile.md](references/profile.md)), keeping `## Overrides (human)` as it is.
- **`/factory status`**: one line per job in `FACTORY/jobs/` whose `job.json` is not `merged` or `stopped`: id, stage, stop, the command that moves it.
- **`/factory retro <job>`**, and on its own when a job's last ticket merges or the human stops the job: follow [references/retro.md](references/retro.md) and write `JOB_DIR/11-retro.md`.

## Rules

- **One writer per file.** You write job state (through `JOB`), `01-feature.md`, `02-questions.md`, `04-interview.md`, `05-spec.md`, `06-design.md`, `designs/brief.md`, `08-go.md`, `rework.md`, `fixes.md`, the `rules-*.md` files (through `scripts/packs.py`), checks files, `pr.md` and the repo profiles; `scripts/ready.py` writes `10-decision.md`. Each agent writes only its own file; the builder also changes code in its worktree.
- **Verdicts are first lines.** Read only the first line of a review, gate or decision to pick the next step. A malformed first line: spawn that agent again. Never guess a verdict.
- **Precedence.** `08-go.md` > `04-interview.md` > `05-spec.md` and `06-design.md` > `03-research.md`. The later artifact wins; live code beats any summary.
- **Choices are the human's.** A Choice is added scope, changed behaviour, an accepted risk, a one-way step, or a pick between real options. Its id names its source: `spec-1`, `build-1`, `code-1`. Write it with options and your recommendation; never settle it yourself.
- **Hands off the code.** You never edit a worktree, never push without the human's yes in this conversation, and never merge.
- **The builder stays in its worktree.** Before every builder turn run `python3 SKILL_DIR/scripts/checkout-guard.py snapshot REPO TICKET_DIR/checkout.json`, and after it `python3 SKILL_DIR/scripts/checkout-guard.py check REPO TICKET_DIR/checkout.json`. `CHECKOUT: CHANGED` → `needs-human`, reason "the main checkout changed during a builder turn": show its lines and ask "These files in the main checkout of `<repo>` changed while the builder worked. Are the changes yours?" Yes → go on. No → resume the builder with the lines, to make that work in `WT`; the human restores the main checkout, because you never edit code.
- **Foreground agents.** Spawn every agent in the foreground and wait for it, because the next step reads the file it writes. Spawn a round's reviewers, and the builders of tickets in different repos, in parallel when the host can, else one after another.
- **Agent inputs.** Pass each agent the paths its `## Inputs` section names, as absolute paths.
- **Resume the builder** = spawn a fresh **builder** with the ticket paths and the one-line instruction: the slices to build, or the round file to fix. It reads its past work from `09-build.md` and the branch. Keep no agent ids.
- **End every reply with the next command** the human runs, or the stop they are at.

## Gotchas

When the human corrects how the factory works (not one job's content), append the correction as one line to `~/.factory/gotchas.md` and say so. Never edit this skill's own files: an update replaces them. The kit's maintainer moves lasting corrections into the skill.

## Files

- [job-files.md](job-files.md): read once per session, before the first `JOB` call.
- `assets/`: `GLOSSARY.md` (the terms; read when a word is unclear).
- [interview.md](interview.md): read at step 6, when the interview starts.
- [multi-repo.md](multi-repo.md): read when a job touches more than one repo, or a ticket has an `after:` list.
- [ship.md](ship.md): read when a ticket's last review round passes, and at each push, CI or merge stop.
- `scripts/job.py`: run for every job-state write (`JOB`). Run it with no arguments to see its commands.
- `scripts/sort.py`: run at step 4. `scripts/git-safe.py`: the builder and reviewers run git in a worktree through it, so one permission rule can allow it.
- `scripts/run-checks.sh`, `gate-diff.py`, `changed-classes.py`, `api-diff.sh`: run at Checks, as `ship.md` shows. `scripts/ready.py`: run after green CI, as `ship.md` shows.
- `scripts/spec-lint.py`: run at step 7, after you write or edit the spec or the design.
- `scripts/checkout-guard.py`: run before and after every builder turn (Rules, The builder stays in its worktree).
- `scripts/packs.py`: run before the spec, before slice 1, and before each review round, as the steps show. Exit 2 is a pack or profile error: stop with `needs-human` and its message.
- `references/`: pass as `REFS` to the agents. You read `grilling.md` and `domain-modeling.md` (the interview), `spec-contract.md` and `to-spec.md` (step 7), `codebase-design-twice.md` (a contested design), `profile.md` (when you write a profile), and `one-way.md`.
- Java build guardrails live in the sibling skill `java-guardrails` (base gate, mutation, contracts, deps): when a ticket adopts one or its build fails on one, pass `SKILLS/java-guardrails` to the builder.
- `THIRD_PARTY_NOTICES.md`: the authors and licences of the references copied from other skills. Read it only when asked. `references/stack/` holds the stack packs; the agents pick theirs through `references/stack/index.md`.

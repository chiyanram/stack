# Architecture

The factory is one skill (`/factory`), four sibling guardrail skills, five role agents, a few scripts and a set of reference files. The skill's
orchestrator runs a fixed line of stations in the repo the session started in. Fresh agents do the work at each
station, markdown files carry every hand-off, build checks enforce what a tool can check, and the human decides at
every stop.

## Aim

The factory is attended: a person is in the conversation for every job, and decides by answering each stop. Between
stops the factory works without asking: it builds every slice, runs the service, runs the checks and the reviews,
watches CI and makes the ready check.

## What it is not

- Not an unattended runner. It starts no job while the person is away, and it holds no sandbox, spend cap or queue
  for runs that nobody watches.

## The line

```mermaid
flowchart LR
  A[Claim and sort] --> B[Profile]
  B --> C[Research]
  C --> D{{Interview}}
  D --> E[Spec and design]
  E -- contested --> F[Gate]
  E -- else --> G
  F --> G{{Go}}
  G --> H[Build a slice]
  H -- next slice --> H
  H -- last slice --> J[Checks]
  J -- RED --> H
  J -- GREEN --> K[Review: code, security, observability, run]
  K -- CHANGES --> H
  K -- every ticket PASS --> L{{Push}}
  L --> M[CI and ready check]
  M -- red --> H
  M -- READY --> N{{Merge}}
  N --> O[Retro]
```

Double-bordered stations stop for the human. A job that asks for less than a merged change ends early on the same
line: after Research with a cited answer, in the Interview at a prototype pick, or at Go with its spec and design; it
goes on from there when the human asks for more. An input too big or too foggy for one job becomes a map
(`mapping.md`): a local file with a destination, the decisions made and the open questions. Each session settles one
question, by asking the human or through a job that ends at research or at a prototype, until the map can list its
route of changes, each one an input for a normal job. The orchestrator runs claim, interview, spec and design, checks and
retro itself, and writes each repo profile; the researcher, designer, spec reviewer, builder and reviewer are fresh agents. Each is a separate agent because it must not share a context: the researcher does not know the wanted change, the designers do not see each other's options, and the spec reviewer and the reviewers do not take the author's word. The
reviewer runs once per lens, and `scripts/ready.py` makes the last check.

| Station | Who | Writes | Follows |
|---|---|---|---|
| Claim and sort | orchestrator | `feature.md`, `job.json` | `SKILL.md` |
| Profile | orchestrator | `repos/<repo>.md` | `profile.md` |
| Research | researcher | `research.md` | the agent file |
| Interview | orchestrator, with the human | `interview.md` | `interviewing.md`, `grilling.md`, `domain-modeling.md` |
| Spec and design | orchestrator | `spec.md`, `design.md`, `rules-<repo>.md` | `to-spec.md`, `spec-contract.md`, `packs.py`, `spec-lint.py` |
| Design twice (a contested design) | designer, once per option | `designs/option-N.md` | `codebase-design-twice.md` |
| Gate (a contested design) | spec reviewer | `gate.md` | the agent file |
| Go | the human | `go.md` | `SKILL.md` stops |
| Build a slice | builder | code in the worktree, `build.md`, `rules.md` | `tickets.md`, `tdd.md`, `git-workflow.md` |
| Checks | orchestrator | `checks-N.md` | `run-checks.sh` |
| Review | reviewer, once per lens | `round-N/review-*.md`, `rules-<lens>.md` | `lens-code.md` with `code-review.md`, `security.md`, `observability.md`, `lens-run.md` (starts the service and tries each slice's manual step) |
| Push, CI, ready | orchestrator, `ready.py` | `pr.md`, `ci-N.md` | `ship.md` |
| Retro | orchestrator | `retro.md` | `retro.md` |

## State

All job state lives in the repo's `.factory/` folder, which `job.py init` keeps out of git through
`.git/info/exclude`:

```
<repo>/.factory/
  repos/<repo>.md          one profile per repo
  repo-list.md             other repos a job may touch
  jobs/<id>/               one folder per job: spec.md, design.md and the other job files, job.json, tickets/<t>/
```

`job.json` is written only by `scripts/job.py`, which moves a job or a ticket to a stage only when that stage's evidence is on disk: the spec passes its lint, each slice has its build section, the checks are green at the reviewed commit, every review passes. Every other file has one writer. A ticket is built in its own
worktree, `../<repo>.factory/<job>-<ticket>`, on a branch named by the profile's branch pattern.
`checkout-guard.py` compares the repo's main checkout before and after each builder turn, so a build that strays
outside its worktree stops the job. A ticket's slices are built in order in that one worktree, never side by side;
work that can be built on its own is its own ticket.

A job's tickets are all built and reviewed before the first push, side by side when they are in different repos, so
a mismatch between two tickets is fixed while both are still local: each reviewer reads the other side of a shared
contract in the sibling ticket's worktree. A ticket waits only for a ticket it names in `after:`, which must be
merged first. The pushes are asked one at a time, in the spec's order.

## Context each agent gets

Agents get paths, never the conversation. Before an agent runs, `scripts/packs.py` selects its stack rules:

```
pack globs  × files in the change      → which packs apply
[lens: …]   × the reviewer's lens      → which rules it reads
[applies: …]× the profile's stack: line→ which versions hold
[enforced: …] × the profile's guardrails: line → rules the build already enforces are left out
```

The result is one small rules file per agent. Method references (`references/*.md`) describe how to do a step;
stack packs (`references/stack/*.md`) hold checkable rules per technology, each with a source. A company standard
is kept the same way in `~/.factory/standards/`, outside every repo: `/factory standard <link>` reads the page,
writes its rules and saves them on the human's yes, and `packs.py` selects from that folder too.

## Where trust comes from

```
code             an API or structure that makes the mistake impossible
static analysis  java-guardrails skill: format, lint, Error Prone, ArchUnit, PIT, locks, API and event contracts
verification     tests first, red on the base branch, the full gate, CI
prose            stack packs and method references, selected per change
human review     Go, each push, the merge (each slice when asked at Go)
```

A rule moves up this list when it can. The guardrail skills are applied to a repo by a factory job; existing
violations are frozen or suppressed per file and new ones fail. Each check is proven in that repo: a planted
violation fails with its message, and the clean repo passes. Once a repo's profile lists a tool under
`guardrails:`, the rules that tool enforces leave what agents read for that repo.

## Hosts

The kit's source is `skills/` and `workers/`. `install.sh` installs it once per user (the default, nothing in the
repo) or into a project (committed with it, so a team runs one version):

```
project (<repo>/)                     user (~/)
.agents/skills/<name>                 .agents/skills/<name>        each skill: factory, java-guardrails, code, …
.claude/skills/<name>  → link         .claude/skills/<name>  → link   for Claude Code
                                      .copilot/skills/<name> → link   for Copilot (a project's .agents/skills is read as is)
.claude/agents/*.md                   .claude/agents/*.md          Claude agents, generated by sync.py
.github/agents/*.agent.md             .copilot/agents/*.agent.md   Copilot agents, generated by sync.py
```

The skill and agent text name no host tool; files carry every hand-off, so either host can run the line.

## How it grows

The retro step proposes changes after each job: a finding with evidence in the job, fixed at the highest level that
works, and routed to the kit, a ticket for the human's tracker or the human's gotchas file. A job that builds is done only
when its retro is written. Each accepted finding is also one line in `~/.factory/lessons.md`, which lists the jobs
that showed it, so a finding that keeps coming back is visible across jobs and repos. The human applies the changes;
the kit never edits itself. A rule is added only when jobs showed it was needed, and deleted when no job needs it.

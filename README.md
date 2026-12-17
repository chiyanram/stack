# Factory kit

A software factory for Claude Code and GitHub Copilot. Install it once; then, in any git repo, `/factory <what you
want>` runs the change through a fixed line: interview, spec and design, a gate, a slice-by-slice build in a
worktree, checks, reviews by lens, push, CI and a ready check. You answer each Choice, approve the design at Go, say
yes to each push, and merge. How it works: [docs/architecture.md](docs/architecture.md).

## Install

```
./install.sh                       ask: for you (the default) or into the git repo you are in
./install.sh --user                for you, in every repo: one copy in ~/.agents/skills, nothing in the repo
./install.sh --project <dir>       into that repo, to commit with it: only when the team wants the kit in the repo
./install.sh --add-safe-rules      also let the factory read its worktrees and run its own scripts without asking (Claude Code); push still asks
./install.sh --clean <dir>         also remove an older install that lived inside <dir>
```

A project install writes `.agents/skills/<name>` (Copilot reads it), links in `.claude/skills/`, and the agents in
`.claude/agents/` and `.github/agents/`; review them with `git status` and commit them yourself. A user install puts
each skill in `~/.agents/skills/<name>`, links it into `~/.claude/skills` and `~/.copilot/skills`, and copies the agents
into `~/.claude/agents` and `~/.copilot/agents`. Either way it never overwrites a skill or agent it did not write, and
never commits. Run it again after you pull a new kit, between jobs, not during one.

## Run a job

1. `cd` into the repo, start Claude Code or Copilot agent mode, and type `/factory <what you want>` or a Jira key.
   The first run creates `.factory/` (kept out of git) and, in a repo
   with no commit, offers an empty first commit.
2. Answer the interview: the questions come in rounds, each with a recommendation. "yes" takes it. Ask for one
   question at a time when you prefer that. The factory never asks what the repo or your machine can answer.
3. Read the Go page and answer each Choice. One-way items are asked alone. Nothing is built before your yes.
4. The builder builds every slice. Then the checks run and fresh reviewers judge the branch, one per lens: code,
   security, observability, and a run of the service against each slice's manual step. To read each slice before
   the next, say "stop per slice" at Go.
5. Say yes to each push. The factory opens the pull request, watches CI, and runs the ready check. A job with
   several tickets builds and reviews them all first, side by side when they are in different repos, and only then
   asks for the pushes, one at a time.
6. Merge on the forge. The factory never merges. It then writes a retro with what to change; you decide.

Ask for less and the job ends earlier: a question about the code ends after research with a cited answer, "design
only" ends at Go with the spec and the design, and a prototype ends at your pick of its variants. Ask for more later
and the same job goes on from there.

An idea too big or too foggy for one job becomes a map: the factory asks where it should end up, lists the open
decisions, and settles one per session (`/factory go <job>`) by asking you, by research or by a prototype. When
none is left it lists the changes in order, each a `/factory` line. The map is a local file in `.factory/`.

Watch progress: `/factory status`, or read `.factory/jobs/<id>/job.json`.

## Commands

```
/factory <input>                         start a job (text, @file, Jira key, spec)
/factory go <job>                        resume a job in a new session (inside a session, just answer)
/factory rework <job> <ticket> <note>    send a ticket back to its builder with your note
/factory profile <repo>                  profile a repo again
/factory status                          open jobs, their stops, the next command
/factory retro <job>                     look back over a job and suggest what to change
/factory standard <link>                 save a company standard as rules for every job (kept in ~/.factory/standards/)
```

## Add the build guardrails to a Java repo

One skill holds proven build checks, in four parts: `java-guardrails` base (Spotless, Checkstyle, PMD, Error Prone,
optional NullAway, ArchUnit, test layout), mutation (PIT), contracts (OpenAPI snapshot and breaking-change diff, event
contracts) and deps (strict locks, dependency analysis). Start a job such as
`/factory add the Java guardrails from the kit`. The job copies the blocks and templates, records today's violations
so only new ones fail, proves each check in the repo, and runs the gate. Then run `/factory profile <repo>` so the
profile lists the tools under `guardrails:`; from then on, agents no longer read the rules those tools enforce.
`java-guardrails/references/rule-map.md` says which rule each check enforces.

## Layout

```
skills/factory/                the skill (source)
  SKILL.md                     the orchestrator: the line, commands, stops, rules
  interviewing.md · tickets.md · ship.md · job-files.md (the steps) · mapping.md · multi-repo.md · new-repo.md · guardrail-checks.md · standards.md (load only when needed)
  references/                  the methods each station follows, and the spec contract
  references/stack/            stack packs: checkable rules per technology, with sources
  scripts/                     job.py (job state and the stage gate) · packs.py (rule selection) · spec-lint.py (spec format) · checkout-guard.py (the builder stayed in its worktree) · run-checks.sh (the gate)
  assets/                      GLOSSARY.md
  THIRD_PARTY_NOTICES.md       the projects the references adapt material from, and their licences
skills/java-guardrails/        the Java build checks a job adds to a repo: base, mutation, contracts, deps
skills/code/ · skills/testing/ the standards the builder and the code reviewer read; notes open only when a change
                               matches them
skills/agent/                  notes for code that calls a language model or runs an agent
skills/verify/                 /verify create, /verify maintain: a repo-local skill that drives the running app
skills/deslop/ · correct/ · explain-pr/ · worktree-audit/   typed-only tools: a behaviour-neutral cleanup, a fix
                               for a repeated agent mistake, a PR explained, worktrees safe to remove
workers/                       the role agents, one source file each
scripts/sync.py                renders the host agent files and links, and checks the kit's structure
scripts/check-versions.py      compares the guardrails' proven versions with the newest releases (maintainer only)
.claude/, .github/, .agents/   generated host adapters (never edit)
docs/architecture.md           how the factory works
AGENTS.md                      rules for changing the kit
install.sh                     the per-user install
```

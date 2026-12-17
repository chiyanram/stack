# Ship kit

This repo is the Ship kit. `install.sh` installs it once per user (the default) or into a project (committed with it). Read `README.md` for use and layout, `docs/how-it-works.md` for how it works, and `GLOSSARY.md` for the terms.

## Sources and generated files

| Edit this | Never edit this | After you edit |
|---|---|---|
| `skills/<name>/` | `.claude/skills/<name>`, `.agents/skills/<name>` (symlinks) | run `scripts/sync.py` |
| `workers/<name>.md` | `.claude/agents/*.md`, `.github/agents/*.agent.md` | run `scripts/sync.py` |
| `skills/ship/assets/GLOSSARY.md` | `GLOSSARY.md` (a link to it) | use its words in `docs/` |
| `skills/ship/THIRD_PARTY_NOTICES.md` | a reference adapted from another author | keep the author's licence text when you adapt more of their work |
| `skills/java-guardrails/` | a repo's applied copy | prove each changed check in a repo: a planted violation fails with its message, the clean repo passes the full gate |

- Run `scripts/sync.py check` before you commit. It exits 1 when a generated file is stale.
- Run `python3 -m unittest discover -s skills/ship/scripts -p 'test_*.py'` after you change a script in `skills/ship/scripts/`, and `python3 -m unittest discover -s scripts -p 'test_*.py'` after you change a script in `scripts/` or a guardrail catalog fragment.
- In Claude Code, the hooks in `.claude/settings.json` run `scripts/kit-guard.py`: they refuse edits to generated files, rerun `sync.py` and the matching tests after each edit, block a `git commit` while a check fails, and flag a commit message that breaks the format below. `.github/workflows/check.yml` runs the same checks on each pull request.
- Agent and skill text names no host tool: no `SendMessage`, no "in one message". Files carry every hand-off.
- A new tool in an agent's `tools:` needs a Copilot alias in `COPILOT_TOOLS` in `sync.py`.

## Structure

`sync.py` checks both shapes and stops on any break.

```
skill: skills/<name>/SKILL.md                  agent: workers/<name>.md
---                                            ---
name: <folder name>                            name: <file name>
description: Use when <intent>. Not for …      description: Use for <role>. Writes <file>.
compatibility: (only when needed)              tools: <Claude tool names>
---                                            model: opus | sonnet
# <Name>                                       ---
(any sections: the steps)                      ## Inputs   the paths the lead agent passes
## Gotchas   corrections, one line each        ## Read     files, in order
## Files     each file no step links + when    ## Do       its method (REFS/<method>.md) + checks
                                               ## Write    the one file it owns
                                               ## Stop     when it ends or raises a Decision
```

- Skill frontmatter holds only the agentskills.io fields: `name`, `description`, `license`, `compatibility`, `metadata`, `allowed-tools`. No host-only fields, no `$ARGUMENTS`.
- A description starts with "Use": it tells the host when to pick it.
- A rule pack (`skills/ship/references/stack/*.md`) has a `Load when:` line under its title, a `[lens: …]` tag on every rule, and a line in `index.md`. Its rules keep their `[source: …]`; a rule moves to the rulebook only through the rulebook's pull request flow, after it held up in real jobs.
- Move text between sections freely; rewording an agent changes its behaviour.
- Tag a pack rule `[enforced: tool:check]` only when that check is in the `java-guardrails` skill, proven, and listed in `java-guardrails/references/rule-map.md`. The tools are `spotless`, `checkstyle`, `pmd`, `archunit`, `errorprone`, `nullaway`, `testlayout`, `pitest`, `locking`, `dependency-analysis`, `oasdiff`, `openapi` and `golden`; `packs.py` rejects any other.

## Rules

- Add a rule, a reference section or a pack rule only when a real job showed an agent needed it, and only for what the kit uses today. Never add what a strong agent already does. Delete what no job has needed.
- To change Ship's loop, edit `skills/ship/SKILL.md` and its steps together.
- `install.sh` writes into a repo only with `--project` or a "project" answer, and then only its skill and agent files; it never touches a repo's code or job files, never commits, never overwrites a skill or agent file Ship did not write, edits `~/.claude/settings.json` only to add rules with `--add-safe-rules` or to remove the old wildcard commit rules it once wrote, and never pushes.
- `README.md` and `docs/` hold only what stays true from job to job: no job ids, ticket details, run results, counts, dates or tool versions.
- Draw a docs diagram in Excalidraw: keep its `.excalidraw` source next to the exported `.svg` in `docs/diagrams/`, and export again after each edit.
- Commit messages are Conventional Commits with a full body: `<type>(<scope>): <subject>`, then what changed and why.

# Ship

Ship takes a change from your request to a reviewed pull request, inside Claude Code or GitHub Copilot. Type
`/ship <what you want>` in any git repo: a lead agent researches the code, asks you what only you can answer, writes
a spec, builds it slice by slice with tests first, has fresh reviewers check it, and opens the PR. You approve the
plan, each push and the merge.

## Get started

- **[Quickstart](docs/quickstart.md):** install Ship and run your first job.
- **[How Ship works](docs/how-it-works.md):** the loop, the lead agent and its subagents, and where state lives.
- **[Review rounds](docs/review.md):** how reviewers judge a change, and why later rounds stay small.

## Reference

- **[Commands](docs/commands.md):** every `/ship` command.
- **[Install options](docs/install.md):** user and project installs, safe rules, and moving from the old `/factory` name.
- **[Java guardrails](docs/java-guardrails.md):** build checks Ship can add to a Gradle Java repo.
- **[Glossary](GLOSSARY.md):** the words Ship uses.

## Other skills in the kit

The installer also adds these skills. Each one works on its own, without `/ship`.

| Skill | Use it to |
|---|---|
| `code`, `testing` | follow the code and test standards the builder and the code reviewer read |
| `agent` | write code that calls a language model or runs an agent |
| `verify` | create and keep a repo-local skill that drives your running app |
| `deslop` | clean a finished branch's diff without changing its behaviour |
| `correct` | stop an agent from repeating a mistake it has made before |
| `explain-pr` | explain one pull request: why, what changed, what to watch |
| `worktree-audit` | find the git worktrees that are safe to remove |
| `java-guardrails` | add or fix the Java build checks |

## Change the kit

Read [AGENTS.md](AGENTS.md) first. Edit only the sources; `scripts/sync.py` writes the copies.

```
skills/ship/                 the /ship skill: SKILL.md (the loop), steps/, methods/ (what subagents read), rules/ (stack rule packs), scripts/
skills/<other>/              the other skills above: SKILL.md, references/ (read), scripts/ (run), assets/ (copied)
workers/                     the subagents, one file each
scripts/                     sync.py (renders and checks the host files), kit-guard.py (the edit and commit hooks)
tests/ship/                  the tests of skills/ship/scripts/
docs/                        these pages; diagrams/ holds each Excalidraw source and its SVG
install.sh                   the installer
LICENSE                      the kit's MIT licence
THIRD_PARTY_NOTICES.md       the authors and licences of the material the skills adapt
REVIEW.md                    how Claude's review tools review this kit; the template work repos get is skills/ship/assets/
.claude/ .agents/ .github/   generated for each host: never edit
```

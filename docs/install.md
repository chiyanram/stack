# Install options

Install Ship for yourself in every repo, or into one project so the team runs one version.

## Choose an install

| Command | Installs |
|---|---|
| `./install.sh` | Asks: for you (the default) or into the git repo you are in. |
| `./install.sh --user` | For you, in every repo. Nothing is written into any repo. |
| `./install.sh --project <dir>` | Into that repo, for the team to commit with it. |
| `./install.sh --add-safe-rules` | Also lets Claude Code read Ship's worktrees and run `git-safe.py`, `job.py`, `sort.py`, `packs.py` and `spec-lint.py` without asking. Its other scripts, and push, still ask. |
| `./install.sh --clean <dir>` | Also removes an older install that lived inside `<dir>`. Its job files stay. |

Run the installer again after you pull a new kit, between jobs, not during one.

## What it writes

| | User install (`~/`) | Project install (`<repo>/`) |
|---|---|---|
| Skills | `.agents/skills/<name>` | `.agents/skills/<name>` (Copilot reads it) |
| Claude Code skill links | `.claude/skills/<name>` | `.claude/skills/<name>` |
| Copilot skill links | `.copilot/skills/<name>` | none needed |
| Claude Code subagents | `.claude/agents/*.md` | `.claude/agents/*.md` |
| Copilot subagents | `.copilot/agents/*.agent.md` | `.github/agents/*.agent.md` |
| Claude Code rules | `.claude/rules/ship/*.md` | `.claude/rules/ship/*.md` |
| Copilot rules | `.copilot/instructions/ship/*.instructions.md` | `.github/instructions/ship/*.instructions.md` |

The installer never overwrites a skill or agent file it did not write, never touches your code or job files, and
never commits or pushes. After a project install, review the new files with `git status` and commit them yourself.

## Move from the old name

Ship used to be called the factory (`/factory`, `.factory/`). Running the new installer removes the old `factory`
skill it installed. On your first `/ship` in a repo that still has `.factory/`, Ship offers to move it to `.ship/`, and
`~/.factory/` to `~/.ship/`. Finish or stop the old jobs first: their worktrees live in `<repo>.factory/`, which
the new scripts do not use.

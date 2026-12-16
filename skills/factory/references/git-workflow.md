# Git Workflow

## Commits

1. **One commit per slice**, made only when the slice's tests pass. The next slice starts from a green state.
   The repo's own commit hooks run on every commit, never `--no-verify`.
2. **One logical change per commit.** A refactor and a feature are two commits. A formatter run over code the slice
   did not change is its own commit, with no behaviour change in it.
3. **The message says why.** Follow the repo's convention: read `git log --oneline -20` before the first commit.
   When the repo has none, write a Conventional Commit with a full body: `<type>(<scope>): <subject>` (`feat`, `fix`,
   `refactor`, `test`, `style`, `docs`, `chore`), a blank line, then a body that says what changed and why, and the
   trailers last.
4. **Work only in the ticket's worktree, and never push.** Every change happens in the worktree, never in the main
   checkout. The orchestrator pushes, after the human's yes.
5. **Changelog** only when the repo already keeps one: write the entry in the same change, phrased as what a
   consumer notices.

## Before every commit

```bash
git diff --staged
git diff --staged -i -G'password|secret|api_?key|token|connectionstring|accountkey|sharedaccesskey' --name-only
```

The secret grep prints file names only; any output means review those files. Then run the profile's `lint` and
`changed tests` rungs.

## Running git as an agent

- Run against an explicit directory: `git -C <path> …`, never `cd`, so one worktree is never taken for another.
- Read machine output in stable formats: `git status --porcelain=v1`, `git diff --name-only`, `git log --format=…`,
  with `--no-pager` and no colour. Set `GIT_TERMINAL_PROMPT=0` so a missing credential fails instead of waiting.
- Tell an empty result from an error by the exit code. `git diff --quiet` and `git grep` exit 1 for "differences" or
  "no match"; another non-zero code is an error. Never turn a failed command into an empty list.
- Run Gradle with `--console=plain` when its output is captured, and read test results from
  `build/test-results/test/*.xml`, not from console prose.

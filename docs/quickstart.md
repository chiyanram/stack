# Quickstart

Install Ship once, then run your first job in any git repo.

## Before you start

You need Claude Code or GitHub Copilot agent mode, `git`, `python3`, and `gh` signed in to your forge.

## Install

From a clone of this repo:

```sh
./install.sh --user
```

This installs Ship for you in every repo and writes nothing into any repo. To commit Ship with one project instead,
see [Install options](install.md).

## Run a job

1. Open a terminal in your repo and start Claude Code or Copilot agent mode.
2. Type what you want:

   ```
   /ship add rate limiting to the export endpoint
   ```

   The input can also be a file (`@notes.md`), a Jira key, or a finished spec. The first run creates `.ship/` in
   the repo and keeps it out of git.
3. **Answer the interview.** Questions come in numbered rounds, each with a recommendation; "yes" takes it. Ship
   never asks what the code or your machine can answer.
4. **Approve the plan.** Ship shows the spec, the design and every Decision. Nothing is built before your yes.
   Say "stop per slice" here to read each slice before the next one.
5. **Wait for the build and review.** The builder builds every slice in its own worktree, the checks run, and fresh
   reviewers judge the branch. See [Review rounds](review.md).
6. **Say yes to the push.** Ship opens the pull request, watches CI, and runs the ready check.
7. **Merge on GitHub.** Ship never merges. After the merge it writes a retro with what to change; you decide.

To resume in a new session, run `/ship status` and then the `/ship go <job>` line it prints.

## Ask for less

A job can end early:

- **A question about the code** ends after research with a cited answer.
- **"design only"** ends at plan approval with the spec and the design.
- **A prototype** ends at your pick of its variants.

Ask for more later and the same job goes on from there. An idea too big for one job becomes a map, which settles one
open question per session and then lists the jobs to run.

## Next steps

- [How Ship works](how-it-works.md)
- [Commands](commands.md)

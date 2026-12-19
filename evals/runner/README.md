# Eval runner

`run_evals.py` starts every eval session of a round from one terminal command, with Claude Code headless
(`claude -p`), a few at a time. It replaces starting cloud sessions by hand from a run sheet.

## Setup on a Mac, once

```bash
java -version                      # must say 25; if not: brew install openjdk@25
claude setup-token                 # sign in, then copy the token it prints
export CLAUDE_CODE_OAUTH_TOKEN=<paste the token>
git clone -b claude/project-thread-g1n88s https://github.com/chiyanram/stack ship-runner
cd ship-runner/evals/runner
```

## Run

```bash
python3 run_evals.py round2.json --dry-run   # checks git access and sign-in, lists the runs
python3 run_evals.py round2.json             # runs them, 3 at a time
```

Stopped half way? Run the same command again: finished runs are skipped. `--only t3-b-1,t3-b-2` picks runs,
`--jobs 2` lowers the load, `--no-push` keeps branches on your machine.

## What each run gets

- A fresh copy of its fixture repo, on branch `eval/<id>`. The agent pushes to a local copy, never to GitHub; the
  runner then pushes `eval/<id>` to the fixture repo.
- A fresh, empty home folder, so your own CLAUDE.md, skills (a user-level Ship install), plugins and memory do not
  reach the agent. Only the kit text in the fixture repo counts. Gradle caches are shared.
- The prompt from the manifest, the model and effort from the manifest, and full permissions
  (`--permission-mode bypassPermissions`) inside its folder, as a cloud session has. Pass
  `--permission-mode auto` to have risky commands checked instead.
- If it ends without pushing, one resume with the fixed answer from the pre-registration, and an autonomy-failure
  mark.

Results land in `eval-runs/<manifest>/`: per run `work/` (the checkout `grade.py` reads), `transcript.jsonl`
and `result.json`, and `summary.csv` with cost, time, turns and autonomy marks for every run.

## Manifests

A manifest lists runs: `id`, fixture `repo` (`owner/name` or a git URL), `prompt` files joined with a blank line,
and an optional `prefix` such as `/ship `. `round2.json` holds all 18 round 2 runs (`round2-remaining.json`, runs 2 to 18, is kept from before the pilot stopped counting); its prompts in
`prompts/round2/` are copies of `evals/ablation/prompt-T3.md`, `prompt-T4.md` and `autonomy-2.md`.

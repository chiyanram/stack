# Ship

From a built ticket to a merged PR: checks, push, PR, CI, the ready check, merge. The forge and its commands come from the profile's `## Factory` section; the commands below are for GitHub (`gh`).

## Checks

Run before every review round and after every CI fix.

1. Take the commands from the profile's `## Check`: lint, then the full gate.
2. Run `SKILL_DIR/scripts/run-checks.sh WT TICKET_DIR/checks-N.md JOB_DIR/05-spec.md -- "<lint>" "<full gate>" "python3 SKILL_DIR/scripts/gate-diff.py --repo . --base BASE_REF"`, and, when the profile's `guardrails:` names `pitest`, one more command: `T=$(python3 SKILL_DIR/scripts/changed-classes.py --repo . --base BASE_REF); [ -z "$T" ] || ./gradlew pitest -PpitTargets="$T"`. It mutates only the classes the branch changed; one surviving mutant fails it, so a test that cannot fail sends the ticket back to the builder. An empty list skips it. When `guardrails:` names `oasdiff`, add `bash SKILL_DIR/scripts/api-diff.sh --repo . --base BASE_REF --spec <the profile's OpenAPI spec path> --err-ignore src/main/openapi/accepted-breaks.txt`: a breaking HTTP change is RED. A break the human accepts goes into `accepted-breaks.txt` only with the human's yes, and `gate-diff.py` flags the new line. The last command fails when the branch loosens a gate (a new suppression, a growing baseline, a looser threshold, a deleted test). In the job that adopts the guardrails, its new baselines fail it by design: set `needs-human`, and the human approves them.
3. The script's first line is `RESULT: GREEN`, `RESULT: RED` or `RESULT: BLOCKED`. GREEN → the review round. RED → resume the builder with the checks file. A second RED in a row → `needs-human`. BLOCKED (exit 2: a tool could not run, such as a missing command or Docker down) → `needs-human` with the row; never treat it as green and never send it to the builder.

The repo's own commit hooks always run. A commit with `--no-verify` is a RED.

## Push (a human stop)

When every ticket built with this one is `passed` (SKILL.md, Tickets), for each of them in the spec's order:

1. Check the diff: `git -C WT diff --name-only BASE_REF...HEAD`. A file under `.github/workflows/`, `.gitlab-ci.yml` or what it includes → `needs-human`, reason "touches CI config: make this change in your own commit". Stop.
2. Write `TICKET_DIR/pr.md` (PR body, below).
3. Set the stop `awaiting-push` and show one screen: `git -C WT log --oneline BASE_REF..HEAD` (every slice), `git -C WT diff --stat BASE_REF...HEAD`, the `## Steps` of the last round's `review-run.md` (or "no slice has a manual step"), the review verdicts, the checks line, the PR title, and `pr.md`. Ask: "Push `BRANCH` to `<repo>` and open a ready PR?" When the branch was pushed before, run `git -C WT fetch origin BRANCH` first. If `git -C WT merge-base --is-ancestor origin/BRANCH HEAD` then fails, the push replaces pushed commits (a rebase or an amend): show them (`git -C WT log --oneline HEAD..origin/BRANCH`) with the `origin/BRANCH` SHA, and ask instead: "Force-push `BRANCH` to `<repo>` with lease? It replaces the pushed commits above."
4. On the human's yes to this question, asked alone (SKILL.md, Stops are questions): `git -C WT push -u origin BRANCH` (the ticket's `branch` in `job.json`); on a yes to the force-push question, `git -C WT push --force-with-lease=BRANCH:<the origin/BRANCH SHA you showed> origin BRANCH`, so the push fails if the branch moved after the human saw it. Plain `--force` never, and never a force push on a yes to the plain question. Then `gh pr view --repo <owner/name> BRANCH`: an open PR for the branch is reused; otherwise `gh pr create --repo <owner/name> --base BASE --head BRANCH --title "<title>" --body-file TICKET_DIR/pr.md`. Never `--draft`. Save the number and URL.

## PR body

1. If the repo has a PR template (`.github/pull_request_template.md`, `.github/PULL_REQUEST_TEMPLATE/`, `.gitlab/merge_request_templates/`), fill it, and put the sections of step 2 inside it.
2. Follow `REFS/pr-template.md`: `## Summary` (the smallest visual, from `06-design.md`), `## Evidence` (before: the new tests failing on BASE, from `09-build.md`; after: the checks run), `## Merge Danger` (door: one-way if any `ONE-WAY` slice, else two-way; blast radius in one word).
3. Under `## Merge Danger`, add **Rollback**: what triggers a rollback, what happens to data written meanwhile, and how long it takes (a slot swap, a redeploy of the previous build, a Terraform revert).
4. Add: the ticket key with 2 to 6 words of context, each AC-n with its test name, the sibling tickets in merge order, each with its repo and its PR link once it is open (multi-repo), and **Left untouched** from `REFS/untouched-and-risk.md`.
5. Leave out factory paths and anything shaped like a secret.

## CI

1. Wait for the newest pipeline of the pushed head SHA: `gh pr checks <n> --repo <owner/name> --watch`. Never re-run a job. Never mark a job flaky.
2. Green → the ready check.
3. Red → write `TICKET_DIR/ci-N.md` (each failed job: name, `gh run view <id> --log-failed` tail). Resume the builder: "CI round N is red. Read `ci-N.md`. Find the root cause and fix it." Then Checks. If the fix changes more than 20 lines (`git diff --shortstat` against the pushed SHA; the profile's `## Factory` may set another number), run a full review round first. Then the push stop again.
4. A second red CI round → `needs-human` with both `ci-*.md` files.
5. A conflict with BASE: the builder runs `git -C WT merge BASE_REF` and resolves it in the worktree. Then Checks and the push stop; after a rebase or an amend on the ticket's branch that stop asks for a force push by name (Push, step 3).
6. No pipeline in the repo: the local full gate counts as CI; the push screen says "CI: none in repo, local full gate GREEN at <sha>".

## Approve and merge

1. Run `python3 SKILL_DIR/scripts/ready.py --job-dir JOB_DIR --ticket-dir TICKET_DIR --wt WT --base BASE_REF`. It writes `TICKET_DIR/10-decision.md`: `READY`, or `ESCALATE` with its reasons (an unanswered Choice, a review not PASS, the patch changed after review, checks not GREEN, a declined finding). Exit 2 → `needs-human` with its message. It can stop a ticket; it never approves one.
2. READY → stage `ready`. Show the human: the PR link, `05-spec.md` ACs, `08-go.md`, the Path, the verdicts, the review Notes, and `10-decision.md`. Say: "Merge it on GitHub when you agree." When another ticket is `passed`, go on to its push stop in the same reply.
3. ESCALATE → `needs-human` with its reasons.
4. On any later command, check the ready tickets: `gh pr view <n> --repo <owner/name> --json state`. `MERGED` → stage `merged`, `git -C REPO worktree remove WT`, start every ticket that waited on it (SKILL.md, Tickets). When every ticket is merged: job stage `done`, backlog line `[x]`.

The factory never merges.

## No remote

A repo with no `origin` remote cannot ship: the profile records it, and the factory stops at the push stop with "no remote". Show `pr.md` so the human can see what would be sent.

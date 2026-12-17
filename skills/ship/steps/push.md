# Ship

From a built ticket to a merged PR: checks, push, PR, CI, the ready check, merge. The profile's `forge:` picks the column; the steps below write the GitHub form.

| Step | `forge: github` | `forge: gitlab` |
|---|---|---|
| find an open PR | `gh pr view --repo <owner/name> BRANCH` | `glab mr view BRANCH -R <owner/name>` |
| open a PR | `gh pr create --repo <owner/name> --base BASE --head BRANCH --title "<title>" --body-file TICKET_DIR/pr.md` | `glab mr create -R <owner/name> -s BRANCH -b BASE -t "<title>" --description-file TICKET_DIR/pr.md -y` |
| wait for CI | `gh pr checks <n> --repo <owner/name> --watch` | `glab ci status -b BRANCH -R <owner/name> --wait` |
| a failed job's log | `gh run view <id> --log-failed` | `glab ci trace <job-id> -R <owner/name>` |
| PR state | `gh pr view <n> --repo <owner/name> --json state` | `glab mr view <n> -R <owner/name> -F json` (its `state`) |

## Checks

Run before every review round and after every CI fix.

1. Set the ticket stage `checks`. Take the commands from the profile's `## Check`: lint, when the profile has one, then the full gate.
2. N = one more than the ticket's last checks file. Run `SKILL_DIR/scripts/run-checks.sh WT TICKET_DIR/checks-N.md JOB_DIR/spec.md --ticket <id> -- "<lint>" "<full gate>" "python3 SKILL_DIR/scripts/gate-diff.py --repo . --base BASE_REF --accepted TICKET_DIR/accepted-gates.txt" "python3 SKILL_DIR/scripts/house-style.py --repo . --base BASE_REF"`; it checks only the AC-n of the ticket's entry under `## Tickets`. When the profile's `guardrails:` names `pitest` or `oasdiff`, or the job adopts the guardrails, add what [guardrail-checks.md](guardrail-checks.md) says.
3. The script's first line is `RESULT: GREEN`, `RESULT: RED` or `RESULT: BLOCKED`. GREEN → the review round. RED → resume the builder with the checks file, and with `SKILLS/java-guardrails` when a guardrail check fails (its SKILL.md picks the part). A second RED in a row → `needs-human`. BLOCKED (a tool could not run, such as a missing command, Docker down, or `gate-diff.py` or `api-diff.sh` exiting 2) → `needs-human` with the row; never treat it as green and never send it to the builder.

## Push (a human stop)

When every ticket built with this one is `passed` ([tickets.md](tickets.md)), for each of them in the spec's order:

1. Check the diff: `git -C WT diff --name-only BASE_REF...HEAD`. A file under `.github/workflows/`, `.gitlab-ci.yml` or what it includes is pushed only when a `ONE-WAY` slice of the ticket names that CI change and `approval.md` answers its Decision; list those files on the push screen. Any other CI file → `needs-human`, reason "touches CI config that plan approval did not cover: make this change in your own commit". Stop.
2. Sort the ticket's risk. **Low** when its final diff is tiny (the limits in [tickets.md](tickets.md) step 4), its Door is two-way, and neither its build nor its reviews raised a Decision. Any other ticket is **high**.
3. Write `TICKET_DIR/pr.md` (PR body, below).
4. Set the stop `awaiting-push` and show one screen: `git -C WT log --oneline BASE_REF..HEAD` (every slice), `git -C WT diff --stat BASE_REF...HEAD`, the `## Steps` of the last round's `review-run.md` (or "no slice has a manual step"), the review verdicts, the checks line, the ticket's `acceptedCheckout` lines when it has any (changes to the main checkout the human accepted), the PR title, and `pr.md`. Ask: "Push `BRANCH` to `<repo>` and open a ready PR?" For a branch pushed before, run `git -C WT fetch origin BRANCH`; when `git -C WT merge-base --is-ancestor origin/BRANCH HEAD` then fails, show `git -C WT log --oneline HEAD..origin/BRANCH` and the `origin/BRANCH` SHA, and ask instead: "Force-push `BRANCH` to `<repo>` with lease? It replaces the pushed commits above." When every ticket at this stop is low risk and none needs a force push, show their screens in one reply and ask once: "Push these N low-risk branches and open ready PRs?" A high-risk ticket and a force push keep their own question, asked alone.
5. On the human's yes (SKILL.md, Stops are questions): run `JOB check <ticket> pushed`, the push gate with no PR number yet; NOT READY TO PUSH → `needs-human` with its lines, and push nothing. Then `git -C WT push -u origin BRANCH` (the ticket's `branch` in `job.json`); on a yes to the force-push question, `git -C WT push --force-with-lease=BRANCH:<that SHA> origin BRANCH`, never plain `--force`. A yes to the plain question covers no force push. Then `gh pr view --repo <owner/name> BRANCH`: an open PR for the branch is reused; otherwise `gh pr create --repo <owner/name> --base BASE --head BRANCH --title "<title>" --body-file TICKET_DIR/pr.md`. Never `--draft`. Record the number and URL in the ticket's `pr` and set the stage `pushed`.

## PR body

<!-- Sections adapted from mattpocock/skills@5863806 skills/engineering/pr/SKILL.md (MIT, Matt Pocock; template credited to Dex Horthy, HumanLayer show-me). See THIRD_PARTY_NOTICES.md. -->

1. If the repo has a PR template (`.github/pull_request_template.md`, `.github/PULL_REQUEST_TEMPLATE/`, `.gitlab/merge_request_templates/`), fill it, and put the sections of step 2 inside it.
2. Write `## Summary` (the smallest visual, from `design.md`), `## Evidence` (**Before:** the new tests failing on BASE, from `build.md`; **After:** the checks run) and `## Merge Danger` (**Door:** one-way if any `ONE-WAY` slice, else two-way; **Blast Radius:** one word; **Risk:** low or high, with the reason from Push step 2). Skip all preambles and keep prose brief.
3. Under `## Merge Danger`, add **Rollback**: what triggers a rollback, what happens to data written meanwhile, and how long it takes (a slot swap, a redeploy of the previous build, a Terraform revert).
4. Add: the ticket key with 2 to 6 words of context, each AC-n with its test name, the sibling tickets in merge order, each with its repo and its PR link once it is open (multi-repo), and **Left untouched** from `REFS/untouched-and-risk.md`.
5. Leave out Ship paths and anything shaped like a secret.

## CI

1. Wait for the newest pipeline of the pushed head SHA: `gh pr checks <n> --repo <owner/name> --watch`. Never re-run a job. Never mark a job flaky.
2. Green → the ready check.
3. Red → write `TICKET_DIR/ci-N.md` (each failed job: name, `gh run view <id> --log-failed` tail). Resume the builder: "CI round N is red. Read `ci-N.md`. Find the root cause and fix it." Then set `roundLimit` to `round + 2`, run Checks and a review round ([tickets.md](tickets.md), step 4), and go to the push stop again.
4. A second red CI round → `needs-human` with both `ci-*.md` files.
5. A conflict with BASE: run `git -C REPO fetch origin` and `git -C BASE_WT checkout -f --detach BASE_REF`, then resume the builder: "Merge `BASE_REF` into the branch and resolve the conflicts." Then go on as step 3 does after its fix.
6. No pipeline in the repo: the local full gate counts as CI; the push screen says "CI: none in repo, local full gate GREEN at <sha>".

## Approve and merge

1. Set the ticket stage `ready`: `JOB` runs the ready check. Refused → `needs-human` with its lines.
2. Moved → show the human: the PR link, `spec.md` ACs, `approval.md`, the Path, the verdicts and the review Notes. Say: "Merge it on GitHub when you agree." Set the stop `awaiting-merge` with the PR link. Add once per job: Ship does not watch the PR after this; Claude Code's auto-fix or PR Steward can fix later CI failures, conflicts with BASE and small review comments. When another ticket is `passed`, go on to its push stop in the same reply.
3. On any later command, check the ready tickets: `gh pr view <n> --repo <owner/name> --json state`. `MERGED` → stage `merged`, `git -C REPO worktree remove WT` and `git -C REPO worktree remove --force BASE_WT` (it holds no work), start every ticket that waited on it ([tickets.md](tickets.md)). When every ticket is merged: the retro (SKILL.md, Other commands), then job stage `done`.

## No remote

A repo with no `origin` remote cannot ship: the profile records it, and Ship stops at the push stop with "no remote". Show `pr.md` so the human can see what would be sent. The ticket stays `passed`, which counts as merged when the job is set `done`. Then write the retro and set the job `done`.

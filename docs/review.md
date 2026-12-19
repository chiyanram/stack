# Review rounds

How fresh reviewers judge a ticket, why later rounds stay small, and how Ship learns which findings mattered.

## Overview

![Review rounds: round 1 reviews the whole diff, fixes.md merges findings by root cause, round 2 reviews only the new changes](diagrams/review.svg)

After the checks are green, Ship starts one fresh reviewer per **lens**. Each reviewer reads the spec, the design and
the diff cold, never the builder's account, and writes one verdict: `PASS` or `CHANGES`. A round passes when every
lens passes.

## Lenses

| Lens | Judges | Runs when |
|---|---|---|
| `code` | correctness, design, tests, the shared contracts between tickets | every round |
| `security` | inputs, auth, secrets, data exposure | any diff that is not tiny |
| `observability` | logs, metrics, traces, alerts and each shared signal | any diff that is not tiny |
| `run` | starts the service and tries each slice's `Manual:` step | a slice has a manual step |

A **tiny** diff is at most 2 files and under 50 changed lines, touches nothing one-way, and no auth, secret, identity,
network, Terraform, app-setting or CI file. `job.py tiny` checks all but the one-way part. It gets the `code` lens only. Once a ticket has had all three diff lenses,
it keeps them. A repo's profile can tighten these limits.

## What counts as a finding

Reviewers report fewer, more useful findings:

- **A pattern once.** A repeated mistake is one finding at its first place, with `Also at:` listing the rest, so one
  fix covers them all.
- **No nits.** Naming, wording, formatting and style that no documented standard names are left out, and so is
  anything a formatter or linter enforces.
- **Pre-existing issues never block.** A problem in code the diff does not touch, copy or newly call is not a
  finding. When it sits in a changed file and the reviewer proved it, it goes under `## Pre-existing` and into the
  PR's "Left untouched" list.
- **Proof.** Each finding says how it was proved: `ran`, `read` or `inferred`. A finding proved only by inference is
  a Note, which never blocks.

A finding only you can settle, such as scope or an accepted risk, becomes a Decision and stops the job for you.

## Later rounds

When a round ends with CHANGES, the lead agent writes `fixes.md`: the blocking findings, with findings that share a
root cause merged into one item tagged with each lens. The builder fixes only those items.

In the next round each reviewer:

- reviews only the changes since the `Reviewed:` commit of its last round,
- checks that each item tagged with its lens is fixed; one still open is CHANGES,
- never raises a closed finding again: one fixed, written as a Note, settled at plan approval, or about code the new changes do
  not touch.

The `run` lens still runs every step. The default round limit is 2. A ticket that still has CHANGES at the limit stops
for you; `/ship rework` gives it two more rounds.

## Push by risk

Before a push, Ship sorts each ticket's risk:

- **Low:** the final diff is tiny, the change is two-way (a revert undoes it), and no Decision came up in the build or
  the reviews. Low-risk tickets are pushed without a question; Ship says so.
- **High:** everything else. Each high-risk push, and every force push, is asked alone.

The PR body states the risk and the reason under **Merge Danger**.

## The ready check

After CI is green, `ready.py` returns **READY** or **ESCALATE**. It escalates when a Decision has no answer, the last
review is missing or not PASS, the patch changed after review, the last checks are not green, or a finding was
declined. Ship then hands the PR to you and stops watching it; Claude Code's auto-fix can handle later CI failures,
conflicts and small review comments.

## Learning from outcomes

Ship judges review by what happened to the change, not by how the comments read. The retro records, per ticket:

- the rounds to PASS, and whether round 1 passed,
- per lens, the findings fixed and the findings declined that you agreed with (false alarms),
- **escapes**: reverts or fix-forwards of earlier merged PRs from this repo, with the lens that saw the code.

Each escape becomes a case in `~/.ship/lessons.md`. Before a change to the reviewer, a lens method or the reviewer's
model, the reviewer is rerun on those cases, and the change is kept only if it still catches them.

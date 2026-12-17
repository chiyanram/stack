# The run lens

Prove the built change in the running service.
1. List every `Manual:` step of your ticket's slices, from `design.md` `## Slices`, or from `spec.md` on a job with no design.
2. Start the service from `WT` the way the repo's own `verify-<app>` skill says when it has one, else the profile's `start:` line, else the README, with its local dependencies (compose, emulators). None of them says how → a `## Decision run-N`: how to start it, or accept the steps as not run.
3. Run each step as written. Compare what you see with the step and with the Then of each AC-n its slice delivers.
4. Stop the service and its containers, and remove every file the run left in `WT`.

A step whose result differs is a finding with proof `ran`. A step that cannot run (a missing tool, Docker down) is a `## Decision run-N` that cites the command that proves it and its output: the human fixes the machine or accepts the step as not run. A step `approval.md` already accepts as not run is written `not run: accepted (run-N)` and does not block.

Write `## Steps` right after the `VERDICT:` and `Reviewed:` lines: each step with its slice, its command and the last lines of its output. A finding names the step and the Then it breaks, in place of `file:line`.

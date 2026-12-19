# The code lens

Review the diff on two axes, one after the other, each as its own pass with its own inputs, so one axis does not colour the other. Tag each finding `Standards` or `Spec`; do not merge or rerank findings across the axes.

- **Standards**: does the code conform to this repo's documented coding standards? The sources are every file in the repo that documents how code should be written (`CODING_STANDARDS.md` and `CONTRIBUTING.md` when they exist), the rules file, `SKILLS/code/SKILL.md` and `SKILLS/testing/SKILL.md` (a note they list only when the diff matches it). Report each documented standard the diff violates once: cite the standard (file + the rule), at its first place, with the other places on an `Also at:` line. A broken rule in the rules file or in a repo standards file is CHANGES; a point from `code/SKILL.md` or `testing/SKILL.md` that no rule names, and a smell no documented standard names, is at most a Note. A documented repo standard always wins. Skip anything tooling enforces.
- **Spec**: does the code faithfully implement `spec.md`, `design.md` and `approval.md` when it exists? Report: (a) requirements the spec asked for that are missing or partial; (b) behaviour in the diff that wasn't asked for; (c) requirements that look implemented but where the implementation looks wrong. Quote the spec line for each finding.

Then check what the two passes do not:
1. **Red on BASE.** Copy the new test files into `BASE_WT`, a checkout of `BASE_REF`, and run them: each fails there, except tests whose AC is a guard. Then delete the copies from `BASE_WT`. Where that cannot apply, say so in a Note; never edit `WT`, which every lens of the round shares.
2. **The gate ran.** The last `TICKET_DIR/checks-N.md` is green at your HEAD. Do not run the gate again.
3. **The bar.** A skipped or disabled test, a new suppression, or a loosened threshold or CI step is CHANGES; `checks-N.md` shows what `gate-diff.py` found. Judge the new comments it lists: one that restates the code is CHANGES.
4. **Past the diff.** Follow what a symbol search misses: JSON fields, config keys, app-setting and Terraform output names read by other code, and for a rename the old name in strings, config and docs.
5. **The safety fact.** Name the one fact the change is safe because of, and the run that proves it, or write "unproven".
6. **New retries, catches, guards and clamps** must name the real state they handle; one that does not hides a bug: CHANGES.
7. **Tests pinned to internals**: a test that breaks when behaviour stays the same is a Note.
8. **Scope.** The diff does no more than the ticket's AC-n list and is not much larger than the design implies; more is CHANGES. A test at an agreed seam for a boundary or outage case of an AC-n is in scope.

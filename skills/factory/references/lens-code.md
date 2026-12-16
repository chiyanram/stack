# The code lens

Run `code-review.md` with these settings: the fixed point is `BASE_REF`; the spec is `05-spec.md`, `06-design.md` and `08-go.md` when it exists; the standards are the repo's own docs, the rules file, `SKILLS/code/SKILL.md` and `SKILLS/testing/SKILL.md` (a note they list only when the diff matches it), and its smell baseline. Run both axes yourself, one after the other. Then check what it does not:
1. **Red on BASE.** Copy the new test files into `BASE_WT`, a checkout of `BASE_REF`, and run them: each fails there, except tests whose AC is a guard. Where that cannot apply, invert one new condition: a mutation that stays green is CHANGES. Then delete the copies from `BASE_WT`.
2. **The gate ran.** Read the last `TICKET_DIR/checks-N.md`: its first line is `RESULT: GREEN` and its `# Checks at <SHA>` line is your HEAD. Do not run the gate again.
3. **The bar.** A skipped or disabled test, a new suppression, or a loosened threshold or CI step is CHANGES; `checks-N.md` shows what `gate-diff.py` found. Judge the new comments it lists: one that restates the code is CHANGES.
4. **Past the diff.** Follow what a symbol search misses: JSON fields, config keys, app-setting and Terraform output names read by other code, and for a rename the old name in strings, config and docs.
5. **The safety fact.** Name the one fact the change is safe because of, and the run that proves it, or write "unproven".
6. **New retries, catches, guards and clamps** must name the real state they handle; one that does not hides a bug: CHANGES.
7. **Tests pinned to internals**: a test that breaks when behaviour stays the same is a Note.
8. **Scope.** The diff does no more than the ticket's AC-n list and is not much larger than the design implies; more is CHANGES.

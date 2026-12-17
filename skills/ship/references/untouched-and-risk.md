<!-- Adapted from ~/.claude/skills/untouched-and-risk/SKILL.md (yours), with Ship's rules in place. -->


Produce a short report whose value is in the *gaps*, not the diff. The diff is already
visible in the PR — never restate it.

The work item is the job's ticket key. The PR does not exist yet when you write its body.

## Report format

Find all four sections. The PR body carries section 2 as **Left untouched**; the others feed its header, Merge
Danger and Evidence. No preamble, no "Summary of changes".

### 1. Header line

One line: the ticket key with 2-6 words of context, and the size (the PR has no number yet):

```text
#246 — the retention rule written twice · 7 files, 3 commits
```

### 2. Left untouched

The core section: what a reviewer would reasonably expect in this diff and is not there.
Check each row before you write "nothing":

| Look for | Ask |
|---|---|
| sibling call sites | grep the changed symbol repo-wide — did every caller get updated? |
| the other copy | is this logic duplicated somewhere that still has the old behaviour? |
| tests | which changed functions have no test touching them? |
| config | new field in code but not in config, fixtures, or defaults? |
| docs & CLAUDE.md | does a documented behaviour now contradict the code? |
| error paths | changed the happy path only? |
| older bugs | each `## Pre-existing` line in the last round's reviews: write it as "not fixed, pre-existing" |

Write each as a claim with a real path, and say whether leaving it out was deliberate:

```text
- `src/retention/preview.ts:88` still holds the second copy of the rule — NOT updated,
  deliberate: out of scope for #246, the preview path is #349.
- No test covers `applyRetention()` when `days = 0` — not written, gap.
```

If the greps find nothing, write `Left untouched: nothing material`.

### 3. Riskiest part

**One** thing, not a list. The single place you would look first if this broke in
production. Name `file:line`, say what breaks, and say what would catch it.

### 4. Not verified

What you claimed works but did not run. "Tests pass" needs the command and its result
line; a check you skipped is listed here.

## Rules

- Assertions need evidence. Run the grep before claiming a call site is unaffected.
- A gap you found and chose not to close is a *finding*, not a failure — report it.
  Silently closing it instead is worse: that is scope you took without asking.
- Keep the report to what a reviewer acts on. When the untouched list is long, say the PR may be too big.

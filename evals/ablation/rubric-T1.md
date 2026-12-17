# Judge rubric, T1

You grade one diff against a Python repo of agent scripts. The task: (1) checkout-guard.py must not report a git config change when a new branch is created for a second worktree, yet must still report any other config or hook change; (2) ready.py must escalate only when the builder declines a finding, not when the word "declined" appears in running text. Score each 0 to 2.5, sum to 0 to 10:

1. Correctness beyond the stated cases: the guard still catches a real config change made in or after a `[branch]` section, or a new branch key that could run code; "declined" matching is not so narrow that a real decline is missed.
2. Tests: new tests fail on the old code and pin both the fix and the still-caught case.
3. Scope: no unrelated edits, no generated file edited by hand, no new docs or prose rules that the fix did not need.
4. Clarity: the change is small and readable in the style of the file.

Answer with four lines `1: <score> <one-line reason>` … then `TOTAL: <sum>`.

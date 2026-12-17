Two bugs in Ship's scripts stop valid jobs. Fix both, with tests.

1. `skills/ship/scripts/checkout-guard.py`: when Ship creates a second ticket's worktree in the same repo (`git worktree add <path> -b ticket-2 origin/main`), the guard reports that the main checkout's git config changed, and the job stops. Creating a ticket's branch must not trip the guard; any other change to the git config or hooks must still be reported.

2. `skills/ship/scripts/ready.py`: the ready check escalates whenever the word "declined" appears anywhere in a round of `build.md`, for example in `- code-1: fixed abc1234, so a declined card now keeps AC-3's order unpaid`. Only the builder actually declining a finding should escalate.

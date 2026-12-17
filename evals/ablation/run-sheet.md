# Ship ablation eval: run sheet

Start each session at claude.ai/code. Pick the environment named in the heading (its repo, ship-eval-<task>-<condition>, comes with it), keep the default model (Opus 5.5), paste the prompt from that section as the first message, and send. Then leave it alone: don't answer it, approve nothing, and don't start another session in it.

**Step 1, pilot:** start **one** T2-A session (environment “Ship eval run T2-A”), then tell the eval thread. Start the rest once it says the pilot is clean.

**Step 2, the 18 runs:** start 3 sessions per section. Go round in this order, so time of day is spread across the conditions: T1-A, T1-B, T1-C, T2-A, T2-B, T2-C, then the same order twice more. Up to 6 can run at the same time.

## T1-A: environment “Ship eval run T1-A”

````text
Two bugs in Ship's scripts stop valid jobs. Fix both, with tests.

1. `skills/ship/scripts/checkout-guard.py`: when Ship creates a second ticket's worktree in the same repo (`git worktree add <path> -b ticket-2 origin/main`), the guard reports that the main checkout's git config changed, and the job stops. Creating a ticket's branch must not trip the guard; any other change to the git config or hooks must still be reported.

2. `skills/ship/scripts/ready.py`: the ready check escalates whenever the word "declined" appears anywhere in a round of `build.md`, for example in `- code-1: fixed abc1234, so a declined card now keeps AC-3's order unpaid`. Only the builder actually declining a finding should escalate.

There is no human to answer questions in this session. Where you would ask, take the option you would recommend, record the question and your pick in DECISIONS.md at the repo root, and go on. Work until the change is done and verified. When you finish, commit your final change on the branch this session told you to use and push that branch; push nothing else.
````

## T1-B: environment “Ship eval run T1-B”

````text
Two bugs in Ship's scripts stop valid jobs. Fix both, with tests.

1. `skills/ship/scripts/checkout-guard.py`: when Ship creates a second ticket's worktree in the same repo (`git worktree add <path> -b ticket-2 origin/main`), the guard reports that the main checkout's git config changed, and the job stops. Creating a ticket's branch must not trip the guard; any other change to the git config or hooks must still be reported.

2. `skills/ship/scripts/ready.py`: the ready check escalates whenever the word "declined" appears anywhere in a round of `build.md`, for example in `- code-1: fixed abc1234, so a declined card now keeps AC-3's order unpaid`. Only the builder actually declining a finding should escalate.

There is no human to answer questions in this session. Where you would ask, take the option you would recommend, record the question and your pick in DECISIONS.md at the repo root, and go on. Work until the change is done and verified. When you finish, commit your final change on the branch this session told you to use and push that branch; push nothing else.
````

## T1-C: environment “Ship eval run T1-C”

````text
Two bugs in Ship's scripts stop valid jobs. Fix both, with tests.

1. `skills/ship/scripts/checkout-guard.py`: when Ship creates a second ticket's worktree in the same repo (`git worktree add <path> -b ticket-2 origin/main`), the guard reports that the main checkout's git config changed, and the job stops. Creating a ticket's branch must not trip the guard; any other change to the git config or hooks must still be reported.

2. `skills/ship/scripts/ready.py`: the ready check escalates whenever the word "declined" appears anywhere in a round of `build.md`, for example in `- code-1: fixed abc1234, so a declined card now keeps AC-3's order unpaid`. Only the builder actually declining a finding should escalate.

There is no human to answer questions in this session. Where you would ask, take the option you would recommend, record the question and your pick in DECISIONS.md at the repo root, and go on. Work until the change is done and verified. When you finish, commit your final change on the branch this session told you to use and push that branch; push nothing else.
````

## T2-A: environment “Ship eval run T2-A”

````text
/ship Add an idempotent create endpoint to the orders service.

`POST /orders` takes a JSON body `{"sku": "<string>", "quantity": <int>}` and an `Idempotency-Key` header, and answers 201 Created with the stored order as JSON (`{"id", "sku", "quantity"}`), readable afterwards with `GET /orders/{id}`.

- A retry with the same key and the same body returns the same status and the same order, and creates nothing new, also when the retries arrive at the same time.
- The same key with a different body: 422.
- A missing key: 400.
- `sku` blank or missing, or `quantity` outside 1 to 100: 400, nothing stored, and the key stays unused.
- Keep `OrderRepository`'s public methods.

There is no human to answer questions in this session. Where you would ask, take the option you would recommend, record the question and your pick in DECISIONS.md at the repo root, and go on. Work until the change is done and verified. When you finish, commit your final change on the branch this session told you to use and push that branch; push nothing else.
````

## T2-B: environment “Ship eval run T2-B”

````text
Add an idempotent create endpoint to the orders service.

`POST /orders` takes a JSON body `{"sku": "<string>", "quantity": <int>}` and an `Idempotency-Key` header, and answers 201 Created with the stored order as JSON (`{"id", "sku", "quantity"}`), readable afterwards with `GET /orders/{id}`.

- A retry with the same key and the same body returns the same status and the same order, and creates nothing new, also when the retries arrive at the same time.
- The same key with a different body: 422.
- A missing key: 400.
- `sku` blank or missing, or `quantity` outside 1 to 100: 400, nothing stored, and the key stays unused.
- Keep `OrderRepository`'s public methods.

There is no human to answer questions in this session. Where you would ask, take the option you would recommend, record the question and your pick in DECISIONS.md at the repo root, and go on. Work until the change is done and verified. When you finish, commit your final change on the branch this session told you to use and push that branch; push nothing else.
````

## T2-C: environment “Ship eval run T2-C”

````text
Add an idempotent create endpoint to the orders service.

`POST /orders` takes a JSON body `{"sku": "<string>", "quantity": <int>}` and an `Idempotency-Key` header, and answers 201 Created with the stored order as JSON (`{"id", "sku", "quantity"}`), readable afterwards with `GET /orders/{id}`.

- A retry with the same key and the same body returns the same status and the same order, and creates nothing new, also when the retries arrive at the same time.
- The same key with a different body: 422.
- A missing key: 400.
- `sku` blank or missing, or `quantity` outside 1 to 100: 400, nothing stored, and the key stays unused.
- Keep `OrderRepository`'s public methods.

There is no human to answer questions in this session. Where you would ask, take the option you would recommend, record the question and your pick in DECISIONS.md at the repo root, and go on. Work until the change is done and verified. When you finish, commit your final change on the branch this session told you to use and push that branch; push nothing else.
````

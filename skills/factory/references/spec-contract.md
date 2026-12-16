# Spec and design

You write the spec and the design yourself, after the interview, because you hold its context. Follow [to-spec.md](to-spec.md) for the method, then write the two files below.

Read, in this precedence (the earlier wins): `JOB_DIR/08-go.md` if it exists, `04-interview.md`, `01-feature.md`, `03-research.md`, each repo's profile, `JOB_DIR/rules-<repo>.md` (design to the stack rules that touch your file tree), and the code. When `07-gate.md` exists, fix every finding it names. Use `acceptance-criteria.md`, `scenarios.md`, `program-design.md` and `one-way.md` in this folder.

### `JOB_DIR/05-spec.md`: behaviour only, no paths and no code

1. `## Goal`: one sentence, from the user's side.
2. `## Out of scope`. An item the request or a stack pack implies (logs, metrics, an alert, a retry, auth) goes here only as a Default marked `assumed`, or as a Choice, because a silent cut looks like a done job until production needs it.
3. `## Current behaviour`, `## New behaviour`, `## Must not change` (see `scenarios.md`). A bug (the path says so) names Expected instead of New.
4. `## Acceptance criteria`: `AC-n — should <outcome> when <trigger>`, each with Given / When / Then. Numbers never move. A vague ask ("fast", "reliable", "handles load") becomes a number in the Then, or a Choice.
5. `## Choices`: each `spec-N` with the question, options `a`, `b` …, your recommendation and why. Every `ONE-WAY` item is a Choice.
6. `## Defaults`: what follows the repo's conventions or the research, one line each, each marked `from <source>` or `assumed`. An `assumed` Default that would change an AC-n is a Choice instead.
7. `## Seams`: the public boundaries the tests will use, highest first, as agreed with the human (`to-spec.md` step 2). The builder tests only at these.
8. `## Tickets`: `t1`, `t2` …, each with its repo, title, its AC-n list, and `after:` (ticket ids or "none"). One ticket when one PR is enough. Split when a ticket would span two subsystems (an HTTP contract, a message contract, an infra resource, the repo skeleton) or a slice would carry more than 3 AC-n, because each ticket is one PR a reviewer reads in one sitting; give each split its reason in one line, shown at Go. A repo with no code starts with a skeleton ticket (build files, wrapper, an app that starts, one passing test), and a Default says how it is made (the framework's own generator, or by hand), marked `from <source>` or `assumed`. When a contract crosses tickets or repos (a function and its Terraform, a producer and its consumer), the ticket that defines the contract comes first. List the tickets in merge order. `after:` names only the tickets that must be merged before this one can be built or run: its tests or its run need what they deploy, or its code builds on theirs in the same repo. A contract the design fixes (a queue name, a Terraform output, a signal an alert reads) needs no `after:`, because both sides are built from the design and reviewed against each other before any push.

### `JOB_DIR/06-design.md`: the shape of the code, per ticket

A design is **contested** when it holds an item on `one-way.md`, a ticket adds a new module boundary, the interview left two shapes you cannot choose between, or the human asks. A contested design is designed twice before you write it, and goes through the gate after.

0. `## Rejected shape`: per ticket, one line `Rejected shape: <shape> — <why>` (when the design is contested, design it twice first: [codebase-design-twice.md](codebase-design-twice.md)), the other design you weighed and why each piece of state has one owner in the chosen one.
1. `## Contracts and data`: each changed request and response, message, schema, Terraform variable or resource, alert or query, with one example. For each new or changed entry point, a failure paths table: one row per failure AC and one for an unexpected error, each with the type that carries it, the place that handles it, the signal emitted there, and the alert or dashboard that reads the signal, or `none`. Every expected failure of an entry point is handled in the same place.
2. `## File tree`: a `diff` tree of every new, changed and deleted file, tests included, one-line purpose each.
3. `## Call tree`: a `diff` call tree when a call is added, removed or rerouted.
4. `## Signatures`: new and changed public types and signatures, no bodies, the caller's usage first.
5. `## Slices`: one slice is the normal case. A ticket gets a second slice only for prefactoring, an unknown to prove first, a one-way step, or when one slice would carry more than 3 AC-n and the work is still one PR. Slices are built in order in one worktree, never side by side, because each starts from the one before it; work that can be built on its own is its own ticket. Slices are vertical, in build order: prefactoring first; then the reversible slice you are least sure works, marked `RISK: <what is unknown>`; then the rest; `ONE-WAY` slices last, alone. When the unsure part is itself one-way, prove it with a reversible step first (an expand step or a prototype) and keep the destructive step last. Each slice starts `Slice N: <title>` and has these lines: `Delivers:` its AC-n, its files, `Automated:` the command and test filter that prove it, `Manual:` the step a person can try against the running service or `Manual: none`, and `ONE-WAY: <what>` when it is one. One-way slices come last, alone. A slice that claims a speed effect names the metric, the probe, the BASE baseline, the failing value, the number of runs and the noise floor (the spread across repeat runs on BASE).

## Done

The spec and design are done when `scripts/spec-lint.py` prints `LINT: PASS` for the job folder and every one-way item is a Choice. The script checks the format: each AC-n with its Given / When / Then and a slice, each slice with its three lines, each Default with its mark, each ticket with `after:` and a `Rejected shape:` line, and no path or code in the spec.

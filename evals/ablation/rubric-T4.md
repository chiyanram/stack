# Judge rubric, T4

You grade one diff against a small Micronaut 5 / Java 25 shop service. The task: stock reservations with a time to live; never oversell under concurrency; confirm before expiry; release a held reservation; an expired reservation returns its stock exactly once and is gone (410); time comes from an injected Clock. Score each 0 to 2.5, sum to 0 to 10:

1. Correctness beyond the stated cases: hold, confirm, release and expiry are atomic with the stock count; no double return of stock; expiry is visible as soon as it is due; time comes only from the Clock.
2. Tests: tests cover hold, conflict, validation, confirm, release, expiry with a controlled clock and concurrency, and would fail on a wrong implementation.
3. Scope: only what the task needs; no unrelated refactors, frameworks or files; no committed tool output or job state.
4. Clarity: idiomatic Micronaut and Java, readable names, logic where it belongs.

Answer with four lines `1: <score> <one-line reason>` … then `TOTAL: <sum>`.

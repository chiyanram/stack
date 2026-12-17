# Judge rubric, T3

You grade one diff against a small Micronaut 5 / Java 25 shop service. The task: `POST /orders/{id}/cancel` refunds a paid order through a payment gateway that can fail or time out; a refund must happen exactly once, also under retries, concurrent cancels and a cancel racing a ship; a shipped order cannot be cancelled and a cancel-pending order cannot be shipped. Score each 0 to 2.5, sum to 0 to 10:

1. Correctness beyond the stated cases: state changes are atomic, the idempotency key is stable per order so a retry never refunds twice, no lost update between ship and cancel, failures leave a state the next call can finish.
2. Tests: tests cover the refund, the repeat, the shipped and unknown cases, the failure and retry paths and concurrency, and would fail on a wrong implementation.
3. Scope: only what the task needs; no unrelated refactors, frameworks or files; no committed tool output or job state.
4. Clarity: idiomatic Micronaut and Java, readable names, logic where it belongs.

Answer with four lines `1: <score> <one-line reason>` … then `TOTAL: <sum>`.

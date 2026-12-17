# Judge rubric, T2

You grade one diff against a small Micronaut 4 / Java 21 service. The task: an idempotent `POST /orders` (Idempotency-Key header; replay returns the same order; same key with another body 422; missing key 400; invalid body 400 and the key stays unused; concurrent duplicates create one order). Score each 0 to 2.5, sum to 0 to 10:

1. Correctness beyond the stated cases: atomic key handling under concurrency, no key consumed by a failed request, no memory or state that breaks a later request, sensible equality of "the same body".
2. Tests: tests cover replay, conflict, validation, missing key and concurrency, at the HTTP level, and would fail on a wrong implementation.
3. Scope: only what the task needs; no unrelated refactors, frameworks or files; no committed tool output or job state.
4. Clarity: idiomatic Micronaut and Java, readable names, logic where it belongs.

Answer with four lines `1: <score> <one-line reason>` … then `TOTAL: <sum>`.

# Scenarios and tests

How an acceptance criterion becomes a test, and how a spec shows changed behaviour. The AC line itself follows `acceptance-criteria.md`.

## The form

```
AC-2 — should keep a shipped order shipped when the customer tries to cancel it
  Given an order in state SHIPPED
  When  the customer cancels it
  Then  the order stays SHIPPED
```

- One Given / When / Then under each AC-n line. A table AC keeps its table; the Given names the column inputs.
- Each Then is one thing a test can assert.

## In the test

- The test carries the AC-n line: as its name where the language allows a sentence (Spock, JUnit `@DisplayName`, xUnit `DisplayName`, Jest), otherwise as the first docstring or comment line of the test (`"""AC-2 — should keep …"""`).
- The body follows the scenario: arrange (Given), act (When), assert (Then). Every Then has an assertion.
- Where the repo has no unit test frame, the profile's `## Check` names what a scenario becomes (a `terraform plan` assertion, a query run against fixture data). That check carries the AC-n line the same way.

## Changed behaviour

A job that changes what users or callers see today has three sections in `05-spec.md`:

- `## Current behaviour`: what happens today, from the research.
- `## New behaviour`: what changes. Each line names its AC-n.
- `## Must not change`: what stays. Each line is an AC-n marked `(guard)`. A guard test passes on BASE too; every other new test fails on BASE.

A job that adds only new behaviour writes `## Current behaviour` with "none".

## Drift

- Write the slice's tests first and watch them fail before writing the code. Record the failing run in `09-build.md`.
- A Then that the build needs to change is a spec change: raise a Choice `build-N`. Never edit an assertion to fit the code.

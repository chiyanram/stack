# Review instructions

How Claude Code Review and `/code-review` review this kit. Kept in step with `skills/ship/assets/REVIEW.md`, the template Ship offers work repos.

## What Important means here

Important is a finding that would break behaviour, leak data or block a rollback: wrong logic, an unscoped query, a secret or personal data in a log, a migration that is not backward compatible. Style, naming and refactoring are not findings.

## Do not report

- Nits.
- Anything CI already enforces: format, lint, types, the build's guardrail checks.
- A defect that was there before this change, unless the change copies it or newly calls it.
- Generated files and lock files.

## How to report

- A pattern once, with every place it occurs, not once per place.
- Behaviour claims cite `file:line` in the source, not an inference from a name.
- After the first review, review only what changed since, and do not reopen a finding that was fixed or declined.

---
paths:
  - "**/*.java"
applyTo: "**/*.java"
---
# Java style

The operator's code style for all Java, tests included, on any framework version. The rules under `## Structural` give CHANGES. The rules under `## Taste` give a Note with the suggested name or extraction, never CHANGES. Formatting is the formatter's job: never report whitespace line by line.

## Structural

### Outcomes and types

- Return an expected outcome (already exists, not found, nothing to do) as a sealed interface with one record per case, not as an exception, because the outcome is then in the signature and the compiler keeps every caller's switch complete.
- Switch over a sealed type with one branch per case and no `default`, because a `default` hides a new case from the compiler.
- Throw an exception only for a fault (something went wrong), as a typed exception, never a bare `RuntimeException` or a hand-built error response, because a fault must keep its type and its trace id.
- Never use `null` to decide a case: use `Optional`, a sealed type or an enum, because a `null` branch is invisible in the signature.
- Use an enum for a closed set of values, never string literals, because a typo in a string compiles.
- At a seam, take a record in and return a sealed result out, because the seam's contract is then two types the compiler checks.

### Seams and visibility

- Keep decisions in pure functions, and keep I/O classes (clients, repositories, function triggers) free of decisions, because a pure decision is tested without mocks.
- Make classes, constructors and methods package-private by default; make one public only when another package calls it, because the public surface is what other code can break.
- Add an interface only at a seam: an I/O boundary or a place with two real implementations. Keep its implementation package-private, and add no interface to a pure internal class, because a one-implementation interface is indirection with no seam.

### final and var

- Declare locals as `final var` (or `final Type` where `var` hides the type), and mark parameters `final`, because a value that cannot change needs no tracing.
- Mark fields `final` unless they are reassigned (the build checks private fields; non-private fields stay with review), because a field that cannot change needs no tracing.

### Comments

- Write no comment that restates the code, Javadoc included; put the why into a name, a type or a test name. The one exception is Javadoc on a seam interface, which states its contract.

### Streams

- Never use `stream().forEach` to change something outside the stream; use `map(…).toList()` or a loop, because `forEach` with a side effect is a loop that hides its mutation.
- Use `.toList()` for a result nobody changes; use `Collectors.toCollection(ArrayList::new)` only when the caller must change it.

## Formatting

- Put one blank line between class members (fields, constructors, methods, nested types) and never two blank lines in a row, inside a member or between them, because the layout should show the structure the same way in every file.
- The repo's full gate runs a formatter (Spotless with google-java-format, or palantir-java-format in an older repo), and the profile records which. A repo with no formatter gets one Note that suggests adding it, because a formatter settles whitespace once and for every file.

## Taste

- Keep each method at cyclomatic complexity 5 or less; when it grows, extract a small private method whose name says what the branch decides.
- Keep a lambda to one expression. A lambda with a local variable, a branch or a side effect becomes a named private method or a method reference, because the name says what the block does.
- Prefer a method reference (`String::trim`, `Objects::nonNull`) where it reads better than the lambda.
- Name by intent: a method is a verb phrase, a type is a noun, no abbreviations, no type suffixes such as `Impl` on a package-private class when a better name exists.
- Split a method that does two things into two private methods, each named for its one job.

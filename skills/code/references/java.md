# Java notes

Read this when the change touches Java code or a Maven or Gradle build file. The general rules are in
[SKILL.md](../SKILL.md).

## Time

- Take an injected `Clock` and call `now(clock)`, never no-argument `now()`, because a test cannot fix the wall clock
  and flakes at midnight or across zones.
- Compute time in `java.time` types (`Instant`, `Duration`), never `Date`, `Calendar` or a raw `long` of millis.
  Convert only at a library or display edge, because `Date` and its formatters are mutable and not thread-safe.

## Streams and collections

- Use sequential streams in code that serves requests or queues. Never `parallelStream()` or `.parallel()`, because
  they run on the one JVM-wide common pool, and one blocking task stalls every other user of it.
- Keep stream lambdas free of I/O, logging and mutation, and never do work in `peek`, because the stream may skip
  those calls and the effect then does not happen.
- Give every `toMap` a merge function, because a duplicate key throws `IllegalStateException` at runtime.
- Collect with `toList()` when nobody changes the result, and with `Collectors.toCollection(ArrayList::new)` when the
  caller must. Never call `sort`, `add` or `remove` on a `toList()` result, because it throws; never rely on a
  `Collectors.toList()` result being mutable, because it promises nothing.
- In a record or class that takes a collection, store `List.copyOf`, `Set.copyOf` or `Map.copyOf` of the argument in
  the compact constructor, never the argument, a view or an array, because the caller keeps the original and can
  change the object later. `copyOf` throws on a `null` element on purpose: parse the `null` away in the adapter, never
  switch to a copy that admits it.

## Java language

- Declare an immutable data carrier (a DTO, an event, a settings group, a value) as a record, because a field added to
  a hand-written class is easily left out of `equals` and `hashCode`.
- Write every `switch` in arrow form, and make one that yields a value a switch expression, because a colon case
  without `break` falls through and a statement case can forget to assign. `default ->` is right only for an `int` or
  `String` selector.
- Dispatch on a sealed type with a pattern `switch`, never an `if`/`else if` chain of `instanceof`, because the chain
  has no exhaustiveness check and a new subtype takes the last branch. Test and bind in one step
  (`x instanceof Type t`), never a test then a cast.
- Name an unused catch parameter, lambda parameter or pattern variable `_`, because a named one reads as used. In a
  record pattern, write the component type or `_`, never `var`.
- Use `var` only when the initializer names the type (a constructor, a factory, a literal), and never with `<>`,
  because the reader cannot see a hidden type and `var` with a diamond infers `Object`. A framework style guide that
  bans `var` does not apply to application code.
- Use `Optional` only as a return type, never as a field, parameter or collection element, because an `Optional`
  parameter has three states and every callee must check all three. Unwrap it with `map`, `orElse`, `orElseGet` or
  `orElseThrow`, never `get()` or `isPresent()` then `get()`, because `get()` hides that it throws.
- Compare `BigDecimal` values with `compareTo`, never `equals`, because `equals` treats 2.0 and 2.00 as different.
- Add, multiply or narrow counts and minor-unit money with `Math.addExact`, `multiplyExact` and `toIntExact`, never
  bare `+`, `*` or an `(int)` cast, because overflow wraps silently to a wrong total.
- Write a multi-line SQL, JSON or HTML string as a text block, never `+`-joined literals with `\n`. Ship's `house-style.py`
  and the java-guardrails Checkstyle rule `jsonTextBlock` fail JSON in an escaped one-line string.
- Open every `AutoCloseable` backed by I/O (a file, a socket, a connection) in a try-with-resources header, because a
  resource not closed when an exception fires leaks until the process runs out of handles. A `Stream` over a
  collection needs none.
- Make a class with only static members `final` with a private constructor, because Java adds a public one. The
  application class with `main` is the exception.
- In a package-private class, make a method `public` only when it overrides, because a public method there widens
  visibility by accident.

## The build

- Use only features that are final in the target JDK, and never compile or run production code with
  `--enable-preview`, because a preview feature may change next release and its class files load only on that JDK.
  Where the target JDK is older than the release that made a feature final, write the form that JDK offers. A new
  project targets the newest JDK the team runs.
- Set the Java level with `--release` (Maven `maven.compiler.release` or `<release>`), never `-source`/`-target` or
  `maven.compiler.source`/`target`, because those compile against the build JDK's API and can emit classes that fail
  on the target JDK.

---
name: java-guardrails
description: Use when a Gradle (Kotlin DSL) Java repo adopts a build guardrail, or its build fails on one - Spotless, Checkstyle, PMD, Error Prone, NullAway, ArchUnit, TestLayoutTest, JaCoCo coverage, PIT ("Had N surviving mutants"), strict lock files ("Locking strict mode", "not part of the dependency lock state"), buildHealth advice, the OpenAPI snapshot ("OpenAPI spec changed"), an oasdiff break from api-diff.sh, or an <Event>ContractTest.
compatibility: Gradle Kotlin DSL on a JDK 25 toolchain (Error Prone needs javac 22+), options.release 21 (25 on Micronaut 5), JUnit 5 platform. Contracts need micronaut-openapi; api-diff.sh needs a local oasdiff or Docker.
---

# Java guardrails

Build checks that make the java-style and testing pack rules fail the build. Four parts, each with its own reference and assets. Adopt them in this order, one MR each or together: base, mutation, contracts, then deps (it locks what the others add).

## Pick the part

| Task or failure | Read |
|---|---|
| Adopt the base gate; a Spotless, Checkstyle, PMD, Error Prone, NullAway, ArchUnit, TestLayoutTest or JaCoCo failure; `quality.mode=warn` for an old repo | `references/base.md` |
| Add PIT; "Had N surviving mutants" | `references/mutation.md` |
| Commit the OpenAPI spec or an event contract; "OpenAPI spec changed", an api-diff.sh break, an `<Event>ContractTest` failure | `references/contracts.md` |
| Add lock files or dependency-analysis, bump a locked version; "Locking strict mode", "not part of the dependency lock state", buildHealth advice | `references/deps.md` |

Each reference has the steps to apply it, how to ratchet old violations, how to prove each check in the repo, and its gotchas. Its asset paths are relative to this folder.

## Gotchas

- Prove every check you add or change: plant one violation, see the build fail with the reference's message, remove it, and run `./gradlew check` green. Never commit the planted change.
- Micronaut 5 jars are Java 25 class files: set `options.release = 25`.

## Files

- `references/base.md`, `references/mutation.md`, `references/contracts.md`, `references/deps.md`: one part each; open the one the table above picks.
- `references/rule-map.md`: which pack rule each check enforces; read only when you add or change a check, or a pack rule's `[enforced: tool:check]` tag.
- `assets/base/`, `assets/mutation/`, `assets/contracts/`, `assets/deps/`: the proven build snippets, catalog fragments, configs and test templates; open them at the steps of their reference.

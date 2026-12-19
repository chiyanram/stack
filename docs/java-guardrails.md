# Java guardrails

Build checks that turn Ship's Java rules into build failures, so no agent can skip them.

## The parts

The `java-guardrails` skill holds four parts. Adopt them in this order:

| Part | Adds |
|---|---|
| base | Spotless, Checkstyle, PMD, Error Prone, optional NullAway, ArchUnit, test layout, optional JaCoCo coverage |
| mutation | PIT mutation tests on the changed classes |
| contracts | an OpenAPI snapshot, a breaking-change diff, and event contract tests |
| deps | strict lock files and dependency analysis |

They need a Gradle Kotlin DSL build. See the skill's `compatibility` line for the JDK and test platform.

## Add them to a repo

1. Start a job:

   ```
   /ship add the Java guardrails from the kit
   ```

   The job copies the blocks and templates, records today's violations so only new ones fail, proves each check in
   the repo, and runs the full gate.
2. After it merges, profile the repo again:

   ```
   /ship profile <repo>
   ```

   The profile now lists the tools under `guardrails:`. From then on, agents no longer read the rules those tools
   enforce; the build teaches them instead.

## Proven checks

Each check is proven in the repo before it counts: a planted violation fails with the expected message, and the clean
repo passes. `skills/java-guardrails/references/rule-map.md` lists which rule each check enforces.

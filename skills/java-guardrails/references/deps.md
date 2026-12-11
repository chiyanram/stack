# Java guardrails: dependencies

Block 11 locks every resolved configuration and the plugin classpath (`LockMode.STRICT`). Block 12 runs `buildHealth` in `check`. Apply it last: it locks what base, mutation and contracts add.

## Apply

1. Merge `assets/deps/gradle/libs.versions.toml.fragment` into `gradle/libs.versions.toml`.
2. Paste blocks 11 and 12 of `assets/deps/build.gradle.kts.snippet`. Put block 11's `buildscript { }` at the very top of `build.gradle.kts`, before `plugins { }`.
3. If the project applies only `java`, add `application` (a service) or `java-library` (a library) to `plugins { }`.
4. Run `./gradlew fixDependencies` once, then `./gradlew buildHealth` until it passes.
5. Write the locks: `./gradlew resolveAndLockAll --write-locks`. Commit every `*.lockfile` it writes (`gradle.lockfile`, `buildscript-gradle.lockfile`, `settings-gradle.lockfile`).
6. Prove it (below), then `./gradlew check`.

## Change a dependency

- After a version bump in the catalog: `./gradlew resolveAndLockAll --update-locks <group>:<module>` (wildcard `<group>:*`), then `./gradlew check`, and commit the locks with the bump.
- After a new or removed dependency, or a plugin bump: `./gradlew resolveAndLockAll --write-locks`.
- Never edit a lock file by hand. Write locks only for a change the branch makes on purpose.
- `buildHealth` prints its advice under `Advice for root project`, one line per dependency, ready to paste (`testImplementation(libs.javaparser.core) (was implementation)`).

## Ratchet

No baseline for either check: fix the `buildHealth` advice in the adoption MR.

## Prove it in the repo

1. Delete `gradle.lockfile` and run `./gradlew check`: it fails with `Locking strict mode: Configuration ':compileClasspath' is locked but does not have lock state.` Restore it with git.
2. Add an unused `implementation(…)` dependency and run `./gradlew check`: it fails with `Resolved '<group:module:version>' which is not part of the dependency lock state`.
3. Run `./gradlew resolveAndLockAll --write-locks` and `./gradlew buildHealth`: it fails with `Unused dependencies which should be removed`.
4. Restore the build file and lock files with git; `./gradlew check` passes.

## Gotchas

- `./gradlew dependencies --write-locks` misses configurations a plugin creates only when its task is realized (`<sourceSet>PmdAuxClasspath`), and strict mode then fails: use `resolveAndLockAll`.
- `fixDependencies` writes a custom source set's configuration unquoted (`integrationTestImplementation(…)`), which Kotlin DSL cannot compile: quote it (`"integrationTestImplementation"(…)`).
- `buildHealth` reports `micronaut-inject-java` as an unused annotation processor; without it a `@MicronautTest` fails. Block 12 excludes it. Exclude any other processor whose generated code the service uses; never delete it.
- Without block 12's bundles, the advice removes `junit-jupiter` and `archunit-junit5`, and `test` stops with `Cannot create Launcher without at least one TestEngine`. The bundles name base's `libs.archunit.junit5`: apply base first.
- On a plain `java` project `buildHealth` analyses nothing and passes (`No project health reports found`).
- A catalog version lowered below the lock passes: Gradle resolves the locked, higher version.
- Spotless's formatter (`palantir-java-format`) is in no lock file: its catalog version is the only pin.

## Files

- `assets/deps/build.gradle.kts.snippet`: blocks 11 and 12; open at step 2.
- `assets/deps/gradle/libs.versions.toml.fragment`: the dependency-analysis version proven with the others; open at step 1.

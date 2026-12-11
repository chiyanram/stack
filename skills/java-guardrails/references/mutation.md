# Java guardrails: mutation testing

PIT fails a changed class when a mutant of it survives the unit tests: that test cannot fail. The `pitest` task is never part of `check`.

## Apply

1. Merge `assets/mutation/gradle/libs.versions.toml.fragment` into `gradle/libs.versions.toml`.
2. Paste block 9 of `assets/mutation/build.gradle.kts.snippet` into `build.gradle.kts` and replace every `__BASE_PACKAGE__` with the base package.
3. Per branch, mutate only the changed classes: `./gradlew pitest -PpitTargets=<comma-separated classes>`. The factory's Checks step builds the list with its `scripts/changed-classes.py`; an empty list skips PIT.
4. Nightly, mutate every class: `./gradlew pitest` with no property, publish `build/reports/pitest/`.
5. Prove it (below), then commit.

## Ratchet

No baseline. The gate is zero surviving mutants in each changed class (`maxSurviving = 0`), with no score target. On a legacy repo the nightly run fails on old survivors: keep that CI job allowed to fail; it reports, it does not gate.

## Read a failure

Survivors are in `build/reports/pitest/mutations.xml` (`status="SURVIVED"` or `"NO_COVERAGE"`, with class, method, line and mutator) or `index.html`. The fix is a test that fails on the mutant, never a suppression.

## Prove it in the repo

1. Pick a main class with a branch. Add a test that cannot fail, such as `assertThat(total).isPositive()`.
2. Run `./gradlew pitest --rerun -PpitTargets=<that class>`: it fails with `Had N surviving mutants, but only 0 survivors allowed`.
3. Replace it with a real test (boundary values): the same run passes.
4. Delete the planted test unless it is the real one you keep.

## Gotchas

- The build adds `Name$*` to each target: an exact class name left 3 survivors in a nested class hidden, and the run passed.
- PIT counts NO_COVERAGE as surviving: a changed class with no test fails. A class with nothing to mutate (a record, an interface) passes.
- `pitest` is up to date when no input changed, and is then skipped: prove with `--rerun`.
- Only the `test` source set runs. An `integrationTest` set (Testcontainers) never runs, so PIT needs no Docker; adding it to `testSourceSets` fails on any red test there.
- A unit test that fails without mutants stops PIT ("did not pass without mutation"): fix it first.
- The plugin prints one Gradle deprecation (`Configuration.setVisible`); `--warning-mode=fail` fails on it.
- `pitest-junit5-plugin` also runs JUnit 6.

## Files

- `assets/mutation/build.gradle.kts.snippet`: block 9; open at step 2.
- `assets/mutation/gradle/libs.versions.toml.fragment`: the PIT versions proven together; open at step 1.

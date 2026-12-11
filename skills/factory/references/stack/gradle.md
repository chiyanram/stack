# Gradle pack

Load when: `**/build.gradle`, `**/build.gradle.kts`, `**/settings.gradle`, `**/settings.gradle.kts`, `**/gradle.properties`, `**/gradle/libs.versions.toml`, `**/gradle/wrapper/*`, `**/gradlew`, `**/gradlew.bat`, `**/gradle.lockfile`.

Apply a rule only when its `applies` tag matches the repo profile's `stack:` line. A rule with no `applies` tag holds for every version. When a version is unknown, apply only the untagged rules and add the Note "version unknown: N version rules skipped". Each reviewer applies only the rules tagged with its lens.

## Micronaut plugin

- Pin the Micronaut Gradle plugins (`io.micronaut.application`, `io.micronaut.library`, `io.micronaut.platform.catalog`) to a plugin release and set the framework separately with `micronaut = "<platform version>"` under `[versions]` in `gradle/libs.versions.toml` (or `micronautVersion` in `gradle.properties`, or `micronaut { version.set("…") }`), because the plugin has its own version line and, unset, it picks its own default platform, not the one the design names. [lens: code] [applies: micronaut>=4] [source: https://micronaut-projects.github.io/micronaut-gradle-plugin/latest/#_selecting_the_micronaut_platform_version]

## Versions

- Declare every dependency and plugin version in `gradle/libs.versions.toml` (`[versions]`, `[libraries]`, `[plugins]`) and use `libs.…` and `alias(libs.plugins.…)` in build files, never a version literal in `build.gradle(.kts)`, because the catalog is the one place each version is set for all projects. A plugin in `settings.gradle(.kts)` cannot use the catalog and keeps its literal. [lens: code] [source: https://docs.gradle.org/current/userguide/version_catalogs.html]

## Wrapper

- Commit `gradlew`, `gradlew.bat` and `gradle/wrapper/` (the JAR included), and change the Gradle version only with `./gradlew wrapper --gradle-version X --gradle-distribution-sha256-sum <sum>`, run twice so the JAR and scripts update too, because the wrapper task, not a hand edit, keeps the files in step. [lens: code] [source: https://docs.gradle.org/current/userguide/gradle_wrapper.html#sec:upgrading_wrapper]
- Set `distributionSha256Sum` in `gradle-wrapper.properties` to the sum published for that exact distribution (the `.sha256` file or https://gradle.org/release-checksums/), because without it a tampered download runs unchecked. [lens: security] [source: https://docs.gradle.org/current/userguide/gradle_wrapper.html#configuring_checksum_verification]
- Treat a change to `gradle-wrapper.jar` as code to verify: compare it with Gradle's published wrapper checksum (`gradle/actions/setup-gradle` v4 does this on GitHub), because a pull request can swap the JAR while it seems only to bump the version. [lens: security] [source: https://docs.gradle.org/current/userguide/gradle_wrapper.html#wrapper_checksum_verification]

## Dependency locking

- Lock dependencies with `dependencyLocking { lockAllConfigurations(); lockMode = LockMode.STRICT }` and commit `gradle.lockfile`, because strict mode fails the build when a locked configuration has no lock state, and each lock fails it when resolution drifts. [lens: code] [enforced: locking:STRICT] [source: https://docs.gradle.org/current/userguide/dependency_locking.html#fine_tuning_dependency_locking_behaviour_with_lock_mode]
- After you change a version in the catalog, run `./gradlew resolveAndLockAll --update-locks group:module` (or `--write-locks` after a new dependency) when the build has that task, else `./gradlew dependencies --write-locks` in each project, and commit the lock files with the bump, because a declared version above the locked one fails resolution until the lock is rewritten. `dependencies` misses configurations a plugin creates only when its task runs (PMD's `<sourceSet>PmdAuxClasspath`), which strict mode then fails. [lens: code] [source: https://docs.gradle.org/current/userguide/dependency_locking.html#sec:understanding_the_locking_mechanism_during_dependency_resolution] [source: https://docs.gradle.org/current/userguide/dependency_locking.html#lock_all_configurations_in_one_build_execution]

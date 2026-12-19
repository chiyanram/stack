# Rule sources

Where each rule in the native rule files comes from, by file and heading. Not installed and not loaded by any agent. `operator` means the human's own rule. Old-format packs keep their `[source: …]` tags until they move to this format.

## gradle.md

- Micronaut plugin: <https://micronaut-projects.github.io/micronaut-gradle-plugin/latest/#_selecting_the_micronaut_platform_version>
- Versions: <https://docs.gradle.org/current/userguide/version_catalogs.html>
- Wrapper: <https://docs.gradle.org/current/userguide/gradle_wrapper.html#sec:upgrading_wrapper>
- Security: <https://docs.gradle.org/current/userguide/gradle_wrapper.html#configuring_checksum_verification>, <https://docs.gradle.org/current/userguide/gradle_wrapper.html#wrapper_checksum_verification>
- Dependency locking: <https://docs.gradle.org/current/userguide/dependency_locking.html#fine_tuning_dependency_locking_behaviour_with_lock_mode>, <https://docs.gradle.org/current/userguide/dependency_locking.html#sec:understanding_the_locking_mechanism_during_dependency_resolution>, <https://docs.gradle.org/current/userguide/dependency_locking.html#lock_all_configurations_in_one_build_execution>

## testing.md

- Build and versions: <https://github.com/micronaut-projects/micronaut-test/releases/tag/v5.0.0>, <https://micronaut-projects.github.io/micronaut-test/latest/guide/#settingUpJUnit5>, <https://docs.junit.org/6.0.0/release-notes/#v6.0.0-overall-deprecations-and-breaking-changes>, <https://docs.junit.org/6.0.0/release-notes/#v6.0.0-junit-platform-deprecations-and-breaking-changes>, <https://docs.junit.org/6.0.0/release-notes/#v6.0.0-junit-vintage-deprecations-and-breaking-changes>
- Test value and shape: operator, <https://github.com/cursor/plugins/blob/d42aff08/pstack/skills/principle-test-behavior-not-implementation/SKILL.md>
- Unit: <https://docs.junit.org/5.11.4/user-guide/index.html#writing-tests-classes-and-methods>, <https://github.com/addyosmani/agent-skills/blob/e997ac5b9a74eab332d5e9793bb38a38c8cfdd74/references/testing-patterns.md#L114-L123>, <https://micronaut-projects.github.io/micronaut-test/latest/guide/#junit5MockingCollaborators>, <https://openjdk.org/jeps/451>, <https://assertj.github.io/doc/#assertj-core-exception-assertions>, <https://docs.junit.org/5.11.4/user-guide/index.html#writing-tests-built-in-extensions-TempDirectory>, <https://docs.junit.org/5.14.5/writing-tests/timeouts.html#default-timeouts>, <https://micronaut-projects.github.io/micronaut-test/latest/guide/#junit5TransactionSemantics>, <https://micronaut-projects.github.io/micronaut-test/latest/guide/#junit5ParallelExecution>

## testcontainers.md

- Containers: <https://java.testcontainers.org/modules/docker_compose/#composecontainer-vs-dockercomposecontainer>, <https://micronaut-projects.github.io/micronaut-test-resources/latest/guide/#quickStart>, <https://java.testcontainers.org/test_framework_integration/junit_5/#limitations>, <https://java.testcontainers.org/modules/docker_compose/#accessing-a-container>, <https://java.testcontainers.org/modules/docker_compose/#wait-strategies-and-startup-timeouts>, <https://java.testcontainers.org/test_framework_integration/junit_5/#extension>, <https://java.testcontainers.org/test_framework_integration/junit_5/#adding-testcontainers-junit-5-support-to-your-project-dependencies>, <https://java.testcontainers.org/features/reuse/>
- Not yet verified: <https://java.testcontainers.org/modules/docker_compose/#example>

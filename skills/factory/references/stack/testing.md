# Testing pack

Load when: `**/src/test/java/**/*.java`, `**/src/integrationTest/**`, `**/src/test/resources/**/*.feature`, `**/src/test/resources/junit-platform.properties`, `**/src/test/resources/application-test.yml`, `**/docker-compose*.y*ml`, `**/compose*.y*ml`, `**/pom.xml`, `**/build.gradle*`.

Apply a rule only when its `applies` tag matches the repo profile's `stack:` line. A rule with no `applies` tag holds for every version. When a version is unknown, apply only the untagged rules and add the Note "version unknown: N version rules skipped". Each reviewer applies only the rules tagged with its lens.

## Build and versions

- Keep JUnit 5.14.x on Micronaut 4 and let `micronaut-test` manage it, because micronaut-test 4.10 manages JUnit 5.14 and no 4.x release targets JUnit 6. [lens: code] [applies: micronaut-test<5] [source: https://github.com/micronaut-projects/micronaut-test/blob/v4.10.2/gradle/libs.versions.toml]
- Use JUnit 6 on Micronaut 5 and keep the module name `micronaut-test-junit5`, because micronaut-test 5.x manages JUnit 6 and the module was not renamed. [lens: code] [applies: micronaut-test>=5] [source: https://github.com/micronaut-projects/micronaut-test/releases/tag/v5.0.0]
- With `@MicronautTest`, add `micronaut-test-junit5`, `junit-jupiter-api`, `junit-jupiter-engine`, and `useJUnitPlatform()` in Gradle, because the extension does not run without them. [lens: code] [source: https://micronaut-projects.github.io/micronaut-test/latest/guide/#settingUpJUnit5]
- Import `junit-bom` and add `junit-jupiter-params` for `@ParameterizedTest`, because module versions must match and the params module is separate. [lens: code] [applies: junit<6] [source: https://docs.junit.org/5.14.5/running-tests/build-support.html#maven-bom]
- Import one `junit-bom` 6.x for platform, Jupiter and Vintage, and never pin a `junit-platform-*` artifact to a `1.x` version, because in JUnit 6 all modules share one version number. [lens: code] [applies: junit>=6] [source: https://docs.junit.org/6.0.0/release-notes/#v6.0.0-overall-deprecations-and-breaking-changes]
- Use Maven Surefire and Failsafe 3.0.0 or newer, because JUnit 6 does not support older versions. [lens: code] [applies: junit>=6] [source: https://docs.junit.org/6.0.0/release-notes/#v6.0.0-junit-platform-deprecations-and-breaking-changes]
- Do not add `junit-vintage-engine` for new tests, because Vintage is deprecated and only for a temporary migration; in JUnit 6 it reports a discovery issue for each JUnit 4 class. [lens: code] [source: https://docs.junit.org/6.0.0/release-notes/#v6.0.0-junit-vintage-deprecations-and-breaking-changes]

## Test value and shape

These hold for unit, integration and acceptance tests alike.

- Before adding or changing a test, answer four questions: what behaviour or contract it protects, which credible regression makes it fail, why existing tests do not already catch that, and whether it needs a production seam nothing else uses. A test with no answer is not added, because a test that cannot name its regression only adds cost. [lens: code] [source: operator]
- Prove each contract once, at the strongest boundary that can see it. A second test that fails for the same reason (the same contract at the same boundary, an integration test re-proving a unit test, a copied fixture) is CHANGES, because duplicated proof doubles the cost of every change. [lens: code] [source: operator]
- Set no coverage target; judge tests by the regressions they catch, because a coverage number rewards tests that assert nothing. [lens: code] [source: operator]
- A test whose expected value is produced by the code under test, a list copied from the type under test, or a fake that implements the behaviour being asserted is CHANGES, because it proves itself, not the code. [lens: code] [source: operator]
- Use AssertJ for every assertion, never JUnit `assertEquals`/`assertTrue`, because AssertJ chains give one readable statement and a precise failure message. [lens: code] [enforced: archunit:assertjOnly] [source: operator]
- Write one fluent `assertThat(…)` chain per outcome. For several fields of one result use `extracting(…).containsExactly(…)` or `usingRecursiveComparison()`, and never `SoftAssertions` or a row of separate `assertThat` calls on one object, because one chain states one outcome. [lens: code] [source: operator]
- Name tests `should<Outcome>When<Trigger>`, because the name is the test's specification. [lens: code] [enforced: archunit:testNamesSayOutcomeAndTrigger] [source: operator]
- Put helper methods at the end of the test class, because the reader meets the tests first. [lens: code] [source: operator]
- Lay out each test body as three blocks (arrange, act, assert) separated by one blank line, with no `// given`, `// when` or `// then` comments, because the blank lines carry the structure and the kit allows no comments that restate code. [lens: code] [enforced: testlayout:TestLayoutTest] [source: operator]
- Assert the exception type (or the sealed outcome) that callers branch on, not the message text, because a message changes with wording and the type is the contract. A test that checks only the message where callers branch on the type is CHANGES. [lens: code] [source: https://github.com/cursor/plugins/blob/d42aff08/pstack/skills/principle-test-behavior-not-implementation/SKILL.md]
- A bug-regression test must fail on the pre-fix code for the reason the bug names, because a regression test that never failed proves the fake, not the fix. [lens: code] [source: operator]

## Unit

- Do not make test classes, test methods or lifecycle methods `private`, because Jupiter does not run private ones. [lens: code] [source: https://docs.junit.org/5.11.4/user-guide/index.html#writing-tests-classes-and-methods]
- Mock only at system boundaries (HTTP, Service Bus, file system, external API, clock), and prefer real > fake > stub > mock, because a test that mocks business logic passes while production breaks. [lens: code] [source: https://github.com/addyosmani/agent-skills/blob/e997ac5b9a74eab332d5e9793bb38a38c8cfdd74/references/testing-patterns.md#L114-L123]
- Replace a collaborator with `@MockBean(Impl.class)` that returns a mock, not a manual `ApplicationContext`, because `@MockBean` swaps the bean for the test class scope only. [lens: code] [source: https://micronaut-projects.github.io/micronaut-test/latest/guide/#junit5MockingCollaborators]
- Add Mockito's inline mock maker with `-javaagent` in the test JVM args (Surefire `argLine` or Gradle `jvmArgs`), because dynamic agent loading warns from Java 21 and a later JDK will refuse it. [lens: code] [applies: java>=21] [source: https://openjdk.org/jeps/451]
- Assert exceptions with AssertJ, `assertThatThrownBy(() -> …).isInstanceOf(…).hasMessageContaining(…)` or `assertThatExceptionOfType(…)`, never try/catch/fail or JUnit `assertThrows`, because it checks the type and the details in one chain. [lens: code] [source: https://assertj.github.io/doc/#assertj-core-exception-assertions]
- Use `@TempDir` for files, not fixed paths, because the extension creates and cleans the directory. [lens: code] [source: https://docs.junit.org/5.11.4/user-guide/index.html#writing-tests-built-in-extensions-TempDirectory]
- Set `junit.jupiter.execution.timeout.default` or `@Timeout` on tests that call I/O, because a hung test blocks CI. [lens: code] [source: https://docs.junit.org/5.14.5/writing-tests/timeouts.html#default-timeouts]
- Set `transactional = false` on `@MicronautTest` when the test checks committed data, because each test runs in a transaction that rolls back by default. [lens: code] [source: https://micronaut-projects.github.io/micronaut-test/latest/guide/#junit5TransactionSemantics]
- Turn on `junit.jupiter.execution.parallel.enabled=true` only with `@ResourceLock` or `@Isolated` on tests that share state, because parallel is off by default and shared state then races. [lens: code] [applies: micronaut-test<5.2] [source: https://docs.junit.org/5.14.5/writing-tests/parallel-execution.html#synchronization]
- With parallel runs, still lock state shared between classes (an H2 `mem` URL, a fixed port, one container), because `@MicronautTest` locks only its own class. [lens: code] [applies: micronaut-test>=5.2] [source: https://micronaut-projects.github.io/micronaut-test/latest/guide/#junit5ParallelExecution]

## Integration

- Start dependencies with an explicit Testcontainers `ComposeContainer` (Compose v2), not `DockerComposeContainer`, because Compose v1 is deprecated by Docker. [lens: code] [source: https://java.testcontainers.org/modules/docker_compose/#composecontainer-vs-dockercomposecontainer]
- Do not turn on Micronaut Test Resources in a module that uses `ComposeContainer`, because the build plugin then starts a second set of containers. [lens: code] [source: https://micronaut-projects.github.io/micronaut-test-resources/latest/guide/#quickStart]
- Run `@Testcontainers` classes sequentially, never with JUnit parallel execution, because only sequential execution is tested. [lens: code] [source: https://java.testcontainers.org/test_framework_integration/junit_5/#limitations]
- Declare ports with `withExposedService("svc-1", port, Wait...)` and read them with `getServiceHost` and `getServicePort`, never hard-coded host ports, because Testcontainers proxies random ports. Service names use `-`, not `_`. [lens: code] [source: https://java.testcontainers.org/modules/docker_compose/#accessing-a-container]
- Give each compose service a wait strategy (`Wait.forHealthcheck()`, `forLogMessage`, `forListeningPort`) with `withStartupTimeout`, because the default only waits up to 60 s for the first port. [lens: code] [source: https://java.testcontainers.org/modules/docker_compose/#wait-strategies-and-startup-timeouts]
- Use `@Testcontainers` and `static @Container` fields for containers shared by a class, because instance fields restart the container for each test method. [lens: code] [source: https://java.testcontainers.org/test_framework_integration/junit_5/#extension]
- Use `org.testcontainers:testcontainers-junit-jupiter`, because the artifact names changed in Testcontainers 2.0. [lens: code] [applies: testcontainers>=2] [source: https://java.testcontainers.org/test_framework_integration/junit_5/#adding-testcontainers-junit-5-support-to-your-project-dependencies]
- Use `org.testcontainers:junit-jupiter`, because that is the 1.x artifact name. [lens: code] [applies: testcontainers<2] [source: https://github.com/micronaut-projects/micronaut-test/blob/v4.10.2/gradle/libs.versions.toml]
- Never put `withReuse(true)` or `testcontainers.reuse.enable` in CI config, because reuse is experimental, not for CI, and works only from `~/.testcontainers.properties` or an environment variable. [lens: code] [source: https://java.testcontainers.org/features/reuse/]

## Acceptance

- Run Cucumber JVM on the JUnit Platform with a `@Suite` class, `@IncludeEngines("cucumber")`, `@SelectPackages` or `@SelectClasspathResource`, and `junit-platform-suite` on the test classpath, because Surefire does not find feature files without the Suite engine. [lens: code] [source: https://github.com/cucumber/cucumber-jvm/tree/main/cucumber-junit-platform-engine#suites-with-different-configurations]
- Remove `junit-platform-runner` and `junit-platform-suite-commons` from the build, because JUnit 6 removed them (`junit-platform-suite` replaces the second). [lens: code] [applies: junit>=6] [source: https://docs.junit.org/6.0.0/release-notes/#v6.0.0-junit-platform-deprecations-and-breaking-changes]
- Set `cucumber.publish.quiet=true` (or leave publish off), because publishing sends reports to an outside service. [lens: security] [source: https://github.com/cucumber/cucumber-jvm/tree/main/cucumber-junit-platform-engine#configuration-options]
- Set `cucumber.junit-platform.naming-strategy=long` with Surefire 3.5.4 or newer (`surefire` for 3.5.2 and older), because otherwise scenario names are lost in reports. [lens: observability] [source: https://github.com/cucumber/cucumber-jvm/tree/main/cucumber-junit-platform-engine#running-cucumber-with-maven-surefire-or-sbt]
- Write a report with `cucumber.plugin` (for example `json:target/cucumber.json`), because CI needs a file to attach. [lens: observability] [source: https://github.com/cucumber/cucumber-jvm/tree/main/cucumber-junit-platform-engine#configuration-options]
- If `cucumber.execution.parallel.enabled=true`, tag scenarios that share state and map the tag to `cucumber.execution.exclusive-resources.<tag>.read-write`, because parallel scenarios otherwise race. [lens: code] [source: https://github.com/cucumber/cucumber-jvm/tree/main/cucumber-junit-platform-engine#exclusive-resources]
- Filter runs with `cucumber.filter.tags` tag expressions, not by commenting out scenarios, because the filter is the supported switch. [lens: code] [source: https://github.com/cucumber/cucumber-jvm/tree/main/cucumber-junit-platform-engine#configuration-options]
- Write steps that say what the system does, not how (no URLs, field names, "click", "type"), because steps must not change when the implementation changes. [lens: code] [source: https://cucumber.io/docs/bdd/better-gherkin/]
- Add a variant as a new scenario, and do not edit existing ones, because that keeps scenarios stable. [lens: code] [source: https://cucumber.io/docs/bdd/better-gherkin/]

## Not yet verified

- Pin image tags in compose files and in `new GenericContainer("img:tag")`, because a floating tag changes the test between runs. The Testcontainers docs do not state this rule (it is a team rule); report it as a Note until verified. [lens: security] [source: https://java.testcontainers.org/modules/docker_compose/#example]

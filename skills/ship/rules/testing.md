---
paths:
  - "**/src/test/java/**/*.java"
  - "**/src/integrationTest/**"
  - "**/src/test/resources/**/*.feature"
  - "**/src/test/resources/junit-platform.properties"
  - "**/src/test/resources/application-test.yml"
  - "**/pom.xml"
  - "**/build.gradle*"
applyTo: "**/src/test/java/**/*.java,**/src/integrationTest/**,**/src/test/resources/**/*.feature,**/src/test/resources/junit-platform.properties,**/src/test/resources/application-test.yml,**/pom.xml,**/build.gradle*"
---
# Testing

## Build and versions

- Use JUnit 6 on Micronaut 5 and keep the module name `micronaut-test-junit5`, because micronaut-test 5.x manages JUnit 6 and the module was not renamed.
- With `@MicronautTest`, add `micronaut-test-junit5`, `junit-jupiter-api`, `junit-jupiter-engine`, and `useJUnitPlatform()` in Gradle, because the extension does not run without them.
- Import one `junit-bom` 6.x for platform, Jupiter and Vintage, and never pin a `junit-platform-*` artifact to a `1.x` version, because in JUnit 6 all modules share one version number.
- Use Maven Surefire and Failsafe 3.0.0 or newer, because JUnit 6 does not support older versions.
- Do not add `junit-vintage-engine` for new tests, because Vintage is deprecated and only for a temporary migration; in JUnit 6 it reports a discovery issue for each JUnit 4 class.

## Test value and shape

These hold for unit, integration and acceptance tests alike.

- Before adding or changing a test, answer four questions: what behaviour or contract it protects, which credible regression makes it fail, why existing tests do not already catch that, and whether it needs a production seam nothing else uses. A test with no answer is not added, because a test that cannot name its regression only adds cost.
- Prove each contract once, at the strongest boundary that can see it. A second test that fails for the same reason (the same contract at the same boundary, an integration test re-proving a unit test, a copied fixture) is CHANGES, because duplicated proof doubles the cost of every change.
- Write no test only to raise coverage; judge tests by the regressions they catch, because a coverage number rewards tests that assert nothing. A repo's own coverage gate still applies.
- A test whose expected value is produced by the code under test, a list copied from the type under test, or a fake that implements the behaviour being asserted is CHANGES, because it proves itself, not the code.
- Use AssertJ for every assertion, never JUnit `assertEquals`/`assertTrue` or Hamcrest; Ship's `house-style.py` fails them in every repo.
- Write one fluent `assertThat(…)` chain per outcome. For several fields of one result use `extracting(…).containsExactly(…)` or `usingRecursiveComparison()`, and never `SoftAssertions` or a row of separate `assertThat` calls on one object, because one chain states one outcome.
- Name tests `should<Outcome>When<Trigger>`, because the name is the test's specification.
- Put helper methods at the end of the test class, because the reader meets the tests first.
- Lay out each test body as three blocks (arrange, act, assert) separated by one blank line, with no `// given`, `// when` or `// then` comments, because the blank lines carry the structure and the kit allows no comments that restate code.
- Assert the exception type (or the sealed outcome) that callers branch on, not the message text, because a message changes with wording and the type is the contract. A test that checks only the message where callers branch on the type is CHANGES.
- A bug-regression test must fail on the pre-fix code for the reason the bug names, because a regression test that never failed proves the fake, not the fix.

## Unit

- Do not make test classes, test methods or lifecycle methods `private`, because Jupiter does not run private ones.
- Mock only at system boundaries (HTTP, Service Bus, file system, external API, clock), and prefer real > fake > stub > mock, because a test that mocks business logic passes while production breaks.
- Replace a collaborator with `@MockBean(Impl.class)` that returns a mock, not a manual `ApplicationContext`, because `@MockBean` swaps the bean for the test class scope only.
- Add Mockito's inline mock maker with `-javaagent` in the test JVM args (Surefire `argLine` or Gradle `jvmArgs`), because dynamic agent loading warns from Java 21 and a later JDK will refuse it.
- Assert exceptions with AssertJ, `assertThatThrownBy(() -> …).isInstanceOf(…).hasMessageContaining(…)` or `assertThatExceptionOfType(…)`, never try/catch/fail or JUnit `assertThrows`, because it checks the type and the details in one chain.
- Use `@TempDir` for files, not fixed paths, because the extension creates and cleans the directory.
- Set `junit.jupiter.execution.timeout.default` or `@Timeout` on tests that call I/O, because a hung test blocks CI.
- Set `transactional = false` on `@MicronautTest` when the test checks committed data, because each test runs in a transaction that rolls back by default.
- With parallel runs, still lock state shared between classes (an H2 `mem` URL, a fixed port, one container), because `@MicronautTest` locks only its own class.

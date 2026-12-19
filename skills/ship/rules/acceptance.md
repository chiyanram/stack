# Acceptance test pack

Load when: `**/*.feature`, `**/src/test/java/**/*Cucumber*.java`, `**/src/test/java/**/*Steps.java`, `**/src/test/java/**/*StepDefinitions.java`.

Cucumber JVM acceptance tests on the JUnit Platform. The other test rules are in `testing.md`.

## Cucumber

- Run Cucumber JVM on the JUnit Platform with a `@Suite` class, `@IncludeEngines("cucumber")`, `@SelectPackages` or `@SelectClasspathResource`, and `junit-platform-suite` on the test classpath, because Surefire does not find feature files without the Suite engine. [lens: code] [source: https://github.com/cucumber/cucumber-jvm/tree/main/cucumber-junit-platform-engine#suites-with-different-configurations]
- Remove `junit-platform-runner` and `junit-platform-suite-commons` from the build, because JUnit 6 removed them (`junit-platform-suite` replaces the second). [lens: code] [applies: junit>=6] [source: https://docs.junit.org/6.0.0/release-notes/#v6.0.0-junit-platform-deprecations-and-breaking-changes]
- Set `cucumber.publish.quiet=true` (or leave publish off), because publishing sends reports to an outside service. [lens: security] [source: https://github.com/cucumber/cucumber-jvm/tree/main/cucumber-junit-platform-engine#configuration-options]
- Set `cucumber.junit-platform.naming-strategy=long` with Surefire 3.5.4 or newer (`surefire` for 3.5.2 and older), because otherwise scenario names are lost in reports. [lens: observability] [source: https://github.com/cucumber/cucumber-jvm/tree/main/cucumber-junit-platform-engine#running-cucumber-with-maven-surefire-or-sbt]
- Write a report with `cucumber.plugin` (for example `json:target/cucumber.json`), because CI needs a file to attach. [lens: observability] [source: https://github.com/cucumber/cucumber-jvm/tree/main/cucumber-junit-platform-engine#configuration-options]
- If `cucumber.execution.parallel.enabled=true`, tag scenarios that share state and map the tag to `cucumber.execution.exclusive-resources.<tag>.read-write`, because parallel scenarios otherwise race. [lens: code] [source: https://github.com/cucumber/cucumber-jvm/tree/main/cucumber-junit-platform-engine#exclusive-resources]
- Filter runs with `cucumber.filter.tags` tag expressions, not by commenting out scenarios, because the filter is the supported switch. [lens: code] [source: https://github.com/cucumber/cucumber-jvm/tree/main/cucumber-junit-platform-engine#configuration-options]
- Write steps that say what the system does, not how (no URLs, field names, "click", "type"), because steps must not change when the implementation changes. [lens: code] [source: https://cucumber.io/docs/bdd/better-gherkin/]
- Add a variant as a new scenario, and do not edit existing ones, because that keeps scenarios stable. [lens: code] [source: https://cucumber.io/docs/bdd/better-gherkin/]

---
paths:
  - "**/*.feature"
  - "**/src/test/java/**/*Cucumber*.java"
  - "**/src/test/java/**/*Steps.java"
  - "**/src/test/java/**/*StepDefinitions.java"
applyTo: "**/*.feature,**/src/test/java/**/*Cucumber*.java,**/src/test/java/**/*Steps.java,**/src/test/java/**/*StepDefinitions.java"
---
# Acceptance tests

Cucumber JVM acceptance tests on the JUnit Platform. The other test rules are in `testing.md`.

## Cucumber

- Run Cucumber JVM on the JUnit Platform with a `@Suite` class, `@IncludeEngines("cucumber")`, `@SelectPackages` or `@SelectClasspathResource`, and `junit-platform-suite` on the test classpath, because Surefire does not find feature files without the Suite engine.
- Remove `junit-platform-runner` and `junit-platform-suite-commons` from the build, because JUnit 6 removed them (`junit-platform-suite` replaces the second).
- If `cucumber.execution.parallel.enabled=true`, tag scenarios that share state and map the tag to `cucumber.execution.exclusive-resources.<tag>.read-write`, because parallel scenarios otherwise race.
- Filter runs with `cucumber.filter.tags` tag expressions, not by commenting out scenarios, because the filter is the supported switch.
- Write steps that say what the system does, not how (no URLs, field names, "click", "type"), because steps must not change when the implementation changes.
- Add a variant as a new scenario, and do not edit existing ones, because that keeps scenarios stable.

## Security

### Cucumber

- Set `cucumber.publish.quiet=true` (or leave publish off), because publishing sends reports to an outside service.

## Observability

### Cucumber

- Set `cucumber.junit-platform.naming-strategy=long` with Surefire 3.5.4 or newer (`surefire` for 3.5.2 and older), because otherwise scenario names are lost in reports.
- Write a report with `cucumber.plugin` (for example `json:target/cucumber.json`), because CI needs a file to attach.

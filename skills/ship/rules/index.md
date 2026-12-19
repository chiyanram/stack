# Rule packs

Shared rules for one technology area each. Facts about one repo belong in its profile; the profile's `## Overrides (human)` wins over every pack.

## Packs

- [java-style.md](java-style.md): the operator's style for all Java, tests included
- [java-micronaut.md](java-micronaut.md): Java code, Micronaut config, build files
- [azure-functions.md](azure-functions.md): function code, `host.json`, the function app's Terraform
- [testing.md](testing.md): unit, integration (Testcontainers, compose) and acceptance (Cucumber) tests
- [gradle.md](gradle.md): Gradle build files, the version catalog, the wrapper and lock files
- [terraform.md](terraform.md): Terraform and its lock and backend files
- [alerts-dashboards.md](alerts-dashboards.md): alerts, KQL, workbooks, dashboards, and the metrics code emits
- [observability-otel.md](observability-otel.md): spans, metrics, logs, context propagation, the telemetry path and sampling

## Rule format

`scripts/packs.py` picks the rules for each change, so no agent reads the packs. Line 3 of a pack is `Load when:` with its file globs. An optional `Applies:` line under it holds for every rule in the pack. Each rule is one bullet that ends with tags:

- `[lens: code|security|observability]`: always.
- `[applies: micronaut>=5]`: only for these versions. A comma means AND; two bullets mean OR. Tools: `java`, `micronaut`, `micronaut-test`, `junit`, `testcontainers`, `azurerm`, `plan`, `telemetry` (`host`, `agent`, `otel`), `metrics-api` (`micrometer`, `otel`).
- `[enforced: tool:check]`: a build check covers it; `java-guardrails/references/rule-map.md` lists the checks.
- `[source: URL]`: always.

Rules under `## Taste` or `## Not yet verified` give a Note, never CHANGES.

## Unsupported combinations

The profile lists each of these that it finds under `stack warnings:` in the profile's `## Ship`. A reviewer that sees one in a diff writes a finding.

| Combination | Why |
|---|---|
| Micronaut 5 on Java < 25 | Java 25 is the Micronaut 5 baseline |
| Micronaut 5 or Java 25 on Linux Consumption | Linux Consumption stops at Java 21 |
| Micronaut 5 with JUnit 5 | micronaut-test 5.x manages JUnit 6 |
| Micronaut 4 with JUnit 6 | micronaut-test 4.10 manages JUnit 5.14 |
| Micronaut 4 on Java 25 | tested in Micronaut CI, not stated as supported |
| JUnit 6 with Surefire or Failsafe < 3.0.0 | not supported by JUnit 6 |
| Flex Consumption with deployment slots | Flex has no slots |
| Azure Functions on Java 8, 11 or 17 | out of support after 2027-09-01 |

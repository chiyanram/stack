# Rule packs

Shared rules for one technology area each. Facts about one repo belong in its profile; the profile's `## Overrides (human)` wins over every pack.

## Packs

- [java-style.md](java-style.md): the operator's style for all Java, tests included
- [java-micronaut.md](java-micronaut.md): Java code, Micronaut config, build files
- [azure-functions.md](azure-functions.md): function code, `host.json`, the function app's Terraform and its telemetry path setup
- [testing.md](testing.md): unit and integration (Testcontainers, compose) tests
- [acceptance.md](acceptance.md): Cucumber acceptance tests, loaded only with feature files and step classes
- [gradle.md](gradle.md): Gradle build files, the version catalog, the wrapper and lock files
- [terraform.md](terraform.md): Terraform and its lock and backend files
- [alerts-dashboards.md](alerts-dashboards.md): alerts, KQL, workbooks, dashboards, and the metrics code emits
- [observability-otel.md](observability-otel.md): spans, metrics, logs, context propagation and sampling

## Rule format

`scripts/packs.py` picks the rules for each change, so no agent reads the packs. Line 3 of a pack is `Load when:` with its file globs. An optional `Applies:` line under it holds for every rule in the pack. A `## ` section whose next line is `Load when code has:` with strings in backticks loads only when one of them is in the listed code or the design (`packs.py --code`, `--text`); the spec side keeps every section. Each rule is one bullet that ends with tags:

- `[lens: code|security|observability]`: always.
- `[applies: micronaut>=5]`: only for these versions. A comma means AND; two bullets mean OR. Tools: `java`, `micronaut`, `micronaut-test`, `junit`, `testcontainers`, `azurerm`, `plan`, `telemetry` (`host`, `agent`, `otel`), `metrics-api` (`micrometer`, `otel`).
- `[enforced: tool:check]`: a build check covers it; `java-guardrails/references/rule-map.md` lists the checks.
- `[source: URL]`: always.

Rules under `## Taste` or `## Not yet verified` give a Note, never CHANGES.

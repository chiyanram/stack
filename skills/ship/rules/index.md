# Rule packs

Shared rules for one technology area each. Facts about one repo belong in its profile; the profile's `## Overrides (human)` wins over every pack.

## Packs

- [java-style.md](java-style.md): the operator's style for all Java, tests included
- [java-micronaut.md](java-micronaut.md): Java code, Micronaut config, build files
- [azure-functions.md](azure-functions.md): function code, `host.json`, the function app's Terraform and its telemetry path setup
- [testing.md](testing.md): unit and integration tests
- [testcontainers.md](testcontainers.md): tests that start containers, loaded only when the code uses Testcontainers
- [acceptance.md](acceptance.md): Cucumber acceptance tests, loaded only with feature files and step classes
- [gradle.md](gradle.md): Gradle build files, the version catalog, the wrapper and lock files
- [terraform.md](terraform.md): Terraform and its lock and backend files
- [alerts-dashboards.md](alerts-dashboards.md): alerts, KQL, workbooks, dashboards, and the metrics code emits
- [otel.md](otel.md): the telemetry path and metrics API choices
- [otel-tracing.md](otel-tracing.md): spans, semantic conventions, Micronaut tracing and sampling, loaded only when the code uses tracing
- [otel-metrics.md](otel-metrics.md): metrics, loaded only when the code records metrics
- [otel-logs.md](otel-logs.md): logs, loaded only when the code configures logging
- [otel-context.md](otel-context.md): context propagation, loaded only when the code propagates context

## Native format

Every pack is a native rule file: `install.sh` copies them to `.claude/rules/ship/` and `.github/instructions/ship/` (a project) or `~/.claude/rules/ship/` and `~/.copilot/instructions/ship/` (you), so Claude Code and Copilot load them by file in every session, not only in `/ship`. Each starts with a header:

- `paths:`: the file globs, one per line; Claude Code reads it.
- `applyTo:`: the same globs, comma-separated; Copilot reads it.
- `ship-code-has:` (optional): `packs.py` keeps the file only when the code or the design has one of these strings.

Rules are plain bullets with no tags. Rules under `## Security` or `## Observability` go to that lens's reviewer; every other heading is the code lens. A rule for one hosting plan or telemetry path says so in its first words ("On Flex Consumption:", "With the Application Insights Java agent:"); the reader checks the profile. The rules target Java 25 and Micronaut 5. Each heading's sources go under the file's section of [SOURCES.md](SOURCES.md). Rules under `## Taste` or `## Not yet verified` give a Note, never CHANGES.

## Tagged format (company standards)

Company standards in `~/.ship/standards/` may still use the older tagged format, which `scripts/packs.py` reads alongside the native one. Line 3 of such a file is `Load when:` with its file globs. An optional `Applies:` line under it holds for every rule in the pack. A `## ` section whose next line is `Load when code has:` with strings in backticks loads only when one of them is in the listed code or the design (`packs.py --code`, `--text`); the spec side keeps every section. Each rule is one bullet that ends with tags:

- `[lens: code|security|observability]`: always.
- `[applies: micronaut>=5]`: only for these versions. A comma means AND; two bullets mean OR. Tools: `java`, `micronaut`, `micronaut-test`, `junit`, `testcontainers`, `azurerm`, `plan`, `telemetry` (`host`, `agent`, `otel`), `metrics-api` (`micrometer`, `otel`).
- `[enforced: tool:check]`: a build check covers it; `java-guardrails/references/rule-map.md` lists the checks.
- `[source: URL]`: always.

Rules under `## Taste` or `## Not yet verified` give a Note, never CHANGES.

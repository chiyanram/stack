# Rule packs

Shared rules for one technology area each. Facts about one repo belong in its profile; the profile's `## Overrides (human)` wins over every pack.

## Which pack to load

Each pack's first line after its title is `Load when:` with its file globs. Load a pack when a file in the diff (or, for the spec side, in the design's file tree) matches one of them. Load every pack that matches; never load the others. A pack with an `Applies:` line under `Load when:` holds only for a repo whose `stack:` line meets it.

- [java-style.md](java-style.md): the operator's style for all Java, tests included
- [java-micronaut.md](java-micronaut.md): Java code, Micronaut config, build files
- [azure-functions.md](azure-functions.md): function code, `host.json`, the function app's Terraform and its telemetry path setup
- [testing.md](testing.md): unit and integration (Testcontainers, compose) tests
- [acceptance.md](acceptance.md): Cucumber acceptance tests, loaded only with feature files and step classes
- [gradle.md](gradle.md): Gradle build files, the version catalog, the wrapper and lock files
- [terraform.md](terraform.md): Terraform and its lock and backend files
- [alerts-dashboards.md](alerts-dashboards.md): alerts, KQL, workbooks, dashboards, and the metrics code emits
- [observability-otel.md](observability-otel.md): spans, metrics, logs, context propagation and sampling

## How agents get the rules

Agents do not read the packs. Before the spec, before slice 1 and before each review round, the lead agent runs `scripts/packs.py`, which matches the globs, the lens and the profile's `stack:` line (`stack: java=21, micronaut=4.10.2, plan=premium, …`) and writes only the rules that apply. A section whose next line is `Load when code has:` with strings in backticks is written only when one of them is in a listed file or in the design (`--code`, `--text`); the spec side keeps every section. It also reads the human's company standards in `~/.ship/standards/`, which have this format. The rules below describe what the script does.

## How to apply a rule

Each rule ends with tags: `[lens: code|security|observability]`, an optional `[applies: …]`, and `[source: URL]`.

1. **Lens.** A reviewer applies only the rules tagged with its lens. The builder and the spec side apply all lenses.
2. **Versions.** `[applies: micronaut>=5]` holds when the profile's `stack:` line says so. A comma means AND; two bullets mean OR. Tools: `java`, `micronaut`, `micronaut-test`, `junit`, `testcontainers`, `azurerm`, `plan`, `telemetry` (`host`, `agent`, `otel`), `metrics-api` (`micrometer`, `otel`). A rule with no `applies` tag holds for every version.
3. **Unknown version.** When the `stack:` line says `unknown` for a tool, skip the rules tagged with it, and add the Note "version unknown: N version rules skipped".
4. **Enforced by the build.** A rule tagged `[enforced: tool:check]` is left out when the profile's `guardrails:` line names that tool; the build error teaches it instead. The `java-guardrails` skill holds the proven checks a Ship job adds to a repo; `java-guardrails/references/rule-map.md` maps each tag to its check.
5. **Notes only.** A rule under `## Not yet verified` or `## Taste` is reported as a Note, never as CHANGES.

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

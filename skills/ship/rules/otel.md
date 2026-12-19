---
paths:
  - "**/src/main/java/**/*.java"
  - "**/host.json"
  - "**/applicationinsights.json"
  - "**/src/main/resources/application*.yml"
  - "**/src/main/resources/logback*.xml"
  - "**/pom.xml"
  - "**/build.gradle*"
  - "**/*.tf"
applyTo: "**/src/main/java/**/*.java,**/host.json,**/applicationinsights.json,**/src/main/resources/application*.yml,**/src/main/resources/logback*.xml,**/pom.xml,**/build.gradle*,**/*.tf"
---
# OpenTelemetry choices

Telemetry rules depend on the repo's path, which its profile records: `telemetry=host` (the Functions host only), `telemetry=agent` (the Application Insights Java agent in the worker) or `telemetry=otel` (`telemetryMode: OpenTelemetry`), and `metrics-api=micrometer` or `metrics-api=otel`.

## Observability

### Choices

- A new Function app uses the OpenTelemetry path (`telemetry=otel`); an existing app keeps the path its profile records until a ticket moves it, because two paths at once duplicate telemetry.
- New metrics code uses the OTel metrics API; a repo already on Micrometer keeps it until a ticket migrates it, because alerts and dashboards need one naming source per repo.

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
ship-code-has:
  - "import io.opentelemetry"
  - "import io.micronaut.tracing"
  - "@NewSpan"
  - "@ContinueSpan"
  - "@WithSpan"
  - "@SpanTag"
  - "@SpanAttribute"
  - "otel."
  - "otel:"
  - "tracing:"
  - "traceparent"
  - "io.micrometer"
  - "@Timed"
  - "@Counted"
  - "MeterRegistry"
  - "metrics:"
---
# OpenTelemetry metrics

## Code

- With Micrometer: add the `micronaut-micrometer-annotation` processor when code uses `@Timed` or `@Counted`, because without it no interceptor runs and no meter is recorded.

## Observability

### Metrics

- With the OTel metrics API: pass the unit at instrument creation in UCUM, never in the name: seconds `s` for durations, `1` for ratios, `{request}` style for counts, because units in names break the naming conventions.
- With the OTel metrics API: name metrics lowercase and dot-namespaced, with no `_total` suffix on a Counter or UpDownCounter, because delta backends misread `_total`.
- Use a Histogram for a duration, a Counter for a monotonic count, an UpDownCounter for an additive value that goes down, and an asynchronous Gauge for a non-additive value, because the instrument fixes the aggregation.
- With the OTel metrics API: give a duration histogram in seconds explicit bucket boundaries (`0.005` to `10`), because the SDK default buckets assume milliseconds and put every value in the first bucket.
- Use only bounded attribute values on metrics (route template, status class, `error.type`), never ids, user input or raw URLs, because past 2000 series a metric folds into an overflow series.
- Alert on metrics, not on sampled traces, because metrics are not sampled.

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
  - "OpenTelemetryAppender"
  - "AsyncAppender"
  - "MDC"
  - "<appender"
---
# OpenTelemetry logs

## Code

- Call `OpenTelemetryAppender.install(openTelemetry)` at start-up when you use the library appender rather than the agent, because the SDK must be set programmatically.

## Security

### Logs

- Name the MDC and key-value attributes to export explicitly (`mdcAttributesIncluded`, `structuredAttributesIncluded`), because every captured key becomes an exported attribute.

## Observability

### Logs

- Log inside an active span, so `trace_id` and `span_id` reach the MDC and every log line joins its trace.
- Never put the OTel Logback appender behind an `AsyncAppender`, because the logging thread loses the trace correlation.
- With the Application Insights Java agent: turn console logging off (Logback `ThresholdFilter` OFF) in a Function that runs the agent, because the console output is sent a second time.
- With `telemetryMode: OpenTelemetry`: write nothing to stdout or stderr and add no console exporter in a Function, because the host captures console output and duplicates it.

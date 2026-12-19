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
  - "Span."
  - "Tracer"
  - "OTEL_SERVICE_NAME"
  - "service.name"
  - "faas."
  - "micronaut-tracing"
  - "opentelemetry-"
  - "sampling"
  - "Sampler"
---
# OpenTelemetry tracing

## Code

### Spans

- End every manual span in `finally` and make it current with try-with-resources (`try (Scope s = span.makeCurrent())`), because an unclosed scope leaks memory and corrupts the context.
- Use `@SpanAttribute` without an explicit name only when the build compiles with `-parameters`, because otherwise the parameter name is gone.

### Micronaut tracing

- Add `micronaut-tracing-opentelemetry-annotation` as an annotation processor when code uses `@NewSpan`, `@ContinueSpan`, `@SpanTag` or `@WithSpan`, because without it no interceptor runs.
- Put `@SpanTag` only on a method that also has `@NewSpan` or `@ContinueSpan`, because otherwise the tag is ignored.
- Import `@WithSpan` and `@SpanAttribute` from `io.opentelemetry.instrumentation.annotations`, not `io.opentelemetry.extension.annotations`, because the package moved.
- Import `micronaut-tracing-bom` at the tracing version when you override it, because a mismatched BOM mixes incompatible OTel artifacts.

## Security

### Spans

- Keep secrets and personal data out of a status description, because it is exported as written.

### Semantic conventions

- Strip `user:pass@` from `url.full` and replace signed-URL query values (`sig` and the like) with `REDACTED`, because these attributes are exported as written.

### Micronaut tracing

- Capture only named headers with `otel.http.{client,server}.{request,response}-headers`, never authorization or cookie headers, because captured headers become span attributes.

## Observability

### Spans

- Name a span with the most general string that identifies the operation (`get_account`, never `get_account/42`), because span names group statistics and an id in the name explodes cardinality.
- Name an HTTP server span `{method} {http.route}`, never the raw URI path, because instrumentation must not use the URI path as the target.
- Set the span kind by role: SERVER for an inbound request or invocation, CLIENT for an outbound call awaiting a reply, PRODUCER to create or send a message, CONSUMER to process one, INTERNAL otherwise, because service maps and latency views are built from the kind.
- Leave span status Unset on success and set Error on failure, with a description only on Error; never set Ok from library code.
- Leave a SERVER span Unset on 4xx and set Error on 5xx; set a CLIENT span Error on 4xx and 5xx, because a 4xx is the caller's fault from the server's view.
- Set `error.type` on a failed span and on its duration metric, and omit it on success, because the span and the metric must agree on the failure class.
- Record an exception once, where it leaves the operation, and never a retried or handled one, because the same exception recorded twice counts twice.
- Add a manual span only for your own business step; leave HTTP and SDK calls to the agent or framework instrumentation, because a hand-made span for them duplicates the automatic one.

### Semantic conventions

- Give HTTP server spans `http.request.method`, `url.path`, `url.scheme`, `http.route` and `http.response.status_code`, and client spans `http.request.method`, `server.address`, `server.port` and `url.full`.
- Give a Function invocation span kind SERVER, the function name as its name, `faas.trigger`, `faas.invocation.id` (not `faas.invocation_id`) and `faas.coldstart`; a timer adds `faas.cron` and `faas.invocation.start_time` (not `faas.time`).
- Put per-invocation identity (`faas.name`, `cloud.resource_id`) on spans, never on the resource, because one function app hosts many functions in one process.
- Set the resource `service.name`, `service.version` and `deployment.environment.name`, and set `OTEL_SERVICE_NAME` for local and container runs of a Function, because without them every app reports as `unknown_service` or `java-function-app`.

### Micronaut tracing

- Add `micronaut-tracing-opentelemetry-http` for HTTP spans and propagation, and set an exporter explicitly, because Micronaut defaults the trace, metric and log exporters to `none`.
- Exclude health and probe paths with `otel.exclusions`, not `tracing.exclusions`, because the OTel module reads only `otel.exclusions`.
- Run either the Java agent or `micronaut-tracing-opentelemetry` in one service, never both, because both instrument the same calls and every span is doubled.

### Sampling

- With host-only telemetry: keep `logging.applicationInsights.samplingSettings.excludedTypes` at `Request;Exception` in `host.json`, because host sampling is on by default and drops invocations and failures. This setting does nothing on the agent or OpenTelemetry path.
- With the Application Insights Java agent: state the sampling choice in `applicationinsights.json`; to keep every request set `sampling.percentage` to `100`, because since agent 3.4.0 the default is about 5 requests per second. Use only percentages close to 100/N (100, 50, 33.333, 25).
- With the Application Insights Java agent: write sampling overrides only on attributes present when the span starts (route, method, messaging destination), never on status code or duration, because those are set later and the override never matches; a sampler cannot keep only failed requests.
- With the Application Insights Java agent: use `telemetryType` in sampling overrides, not `telemetryKind`.
- Expect logs inside an unsampled request to be dropped with it, and a Function request not to be recorded when its caller did not sample, because sampling is per trace and follows the parent.

## Not yet verified

- Messaging spans: name `{messaging.operation.name} {destination}`; for Service Bus set `messaging.system.name="azure.servicebus"`, settle operations `complete|abandon|dead_letter|defer|delete`, `azure.servicebus.message.delivery_count`. These conventions have Development status and older instrumentation emits `messaging.system`; report as a Note until the repo pins its semantic-convention version.
- Record exceptions as log records rather than span events (`OTEL_SEMCONV_EXCEPTION_SIGNAL_OPT_IN=logs`), because the span-event convention is deprecated. Development status; report as a Note until the version is pinned.

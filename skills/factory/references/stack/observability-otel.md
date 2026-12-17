# OpenTelemetry pack

Load when: `**/src/main/java/**/*.java`, `**/host.json`, `**/applicationinsights.json`, `**/src/main/resources/application*.yml`, `**/src/main/resources/logback*.xml`, `**/pom.xml`, `**/build.gradle*`, `**/*.tf`.

Applies: `telemetry=host|agent|otel`.

Spans, metrics, logs and context propagation in code and config. Telemetry rules depend on the repo's path, which the profile's `stack:` line records as `telemetry=host` (the Functions host only), `telemetry=agent` (the Application Insights Java agent in the worker) or `telemetry=otel` (`telemetryMode: OpenTelemetry`), and `metrics-api=micrometer` or `metrics-api=otel`.

## Choices

- A new Function app uses the OpenTelemetry path (`telemetry=otel`); an existing app keeps the path its profile records until a ticket moves it, because two paths at once duplicate telemetry. [lens: observability] [source: operator]
- New metrics code uses the OTel metrics API; a repo already on Micrometer keeps it until a ticket migrates it, because alerts and dashboards need one naming source per repo. [lens: observability] [source: operator]

## Spans

- Name a span with the most general string that identifies the operation (`get_account`, never `get_account/42`), because span names group statistics and an id in the name explodes cardinality. [lens: observability] [source: https://opentelemetry.io/docs/specs/otel/trace/api/#span]
- Name an HTTP server span `{method} {http.route}`, never the raw URI path, because instrumentation must not use the URI path as the target. [lens: observability] [source: https://opentelemetry.io/docs/specs/semconv/http/http-spans/#name]
- Set the span kind by role: SERVER for an inbound request or invocation, CLIENT for an outbound call awaiting a reply, PRODUCER to create or send a message, CONSUMER to process one, INTERNAL otherwise, because service maps and latency views are built from the kind. [lens: observability] [source: https://opentelemetry.io/docs/specs/otel/trace/api/#spankind]
- Leave span status Unset on success and set Error on failure, with a description only on Error; never set Ok from library code. [lens: observability] [source: https://opentelemetry.io/docs/specs/otel/trace/api/#set-status]
- Leave a SERVER span Unset on 4xx and set Error on 5xx; set a CLIENT span Error on 4xx and 5xx, because a 4xx is the caller's fault from the server's view. [lens: observability] [source: https://opentelemetry.io/docs/specs/semconv/http/http-spans/#status]
- Set `error.type` on a failed span and on its duration metric, and omit it on success, because the span and the metric must agree on the failure class. [lens: observability] [source: https://opentelemetry.io/docs/specs/semconv/general/recording-errors/]
- Record an exception once, where it leaves the operation, and never a retried or handled one, because the same exception recorded twice counts twice. [lens: observability] [source: https://opentelemetry.io/docs/specs/semconv/general/recording-errors/]
- Keep secrets and personal data out of a status description, because it is exported as written. [lens: security] [source: https://opentelemetry.io/docs/specs/semconv/general/recording-errors/]
- End every manual span in `finally` and make it current with try-with-resources (`try (Scope s = span.makeCurrent())`), because an unclosed scope leaks memory and corrupts the context. [lens: code] [source: https://opentelemetry.io/docs/languages/java/api/#context]
- Add a manual span only for your own business step; leave HTTP and SDK calls to the agent or framework instrumentation, because a hand-made span for them duplicates the automatic one. [lens: observability] [source: https://opentelemetry.io/docs/zero-code/java/agent/annotations/]
- Use `@SpanAttribute` without an explicit name only when the build compiles with `-parameters`, because otherwise the parameter name is gone. [lens: code] [source: https://opentelemetry.io/docs/zero-code/java/agent/annotations/]

## Metrics

- Pass the unit at instrument creation in UCUM, never in the name: seconds `s` for durations, `1` for ratios, `{request}` style for counts, because units in names break the naming conventions. [lens: observability] [applies: metrics-api=otel] [source: https://opentelemetry.io/docs/specs/semconv/general/metrics/#instrument-units]
- Name metrics lowercase and dot-namespaced, with no `_total` suffix on a Counter or UpDownCounter, because delta backends misread `_total`. [lens: observability] [applies: metrics-api=otel] [source: https://opentelemetry.io/docs/specs/semconv/general/naming/]
- Use a Histogram for a duration, a Counter for a monotonic count, an UpDownCounter for an additive value that goes down, and an asynchronous Gauge for a non-additive value, because the instrument fixes the aggregation. [lens: observability] [source: https://opentelemetry.io/docs/specs/otel/metrics/supplementary-guidelines/#instrument-selection]
- Give a duration histogram in seconds explicit bucket boundaries (`0.005` to `10`), because the SDK default buckets assume milliseconds and put every value in the first bucket. [lens: observability] [applies: metrics-api=otel] [source: https://opentelemetry.io/docs/specs/semconv/http/http-metrics/#metric-httpserverrequestduration]
- Use only bounded attribute values on metrics (route template, status class, `error.type`), never ids, user input or raw URLs, because past 2000 series a metric folds into an overflow series. [lens: observability] [source: https://opentelemetry.io/docs/specs/otel/metrics/sdk/#cardinality-limits]
- Add the `micronaut-micrometer-annotation` processor when code uses `@Timed` or `@Counted`, because without it no interceptor runs and no meter is recorded. [lens: code] [applies: metrics-api=micrometer] [source: https://micronaut-projects.github.io/micronaut-micrometer/latest/guide/index.html]
- Alert on metrics, not on sampled traces, because metrics are not sampled. [lens: observability] [source: https://learn.microsoft.com/en-us/azure/azure-monitor/app/opentelemetry-sampling]

## Logs

- Log inside an active span, so `trace_id` and `span_id` reach the MDC and every log line joins its trace. [lens: observability] [source: https://github.com/open-telemetry/opentelemetry-java-instrumentation/blob/main/docs/logger-mdc-instrumentation.md]
- Never put the OTel Logback appender behind an `AsyncAppender`, because the logging thread loses the trace correlation. [lens: observability] [source: https://github.com/open-telemetry/opentelemetry-java-instrumentation/blob/main/instrumentation/logback/logback-appender-1.0/library/README.md]
- Call `OpenTelemetryAppender.install(openTelemetry)` at start-up when you use the library appender rather than the agent, because the SDK must be set programmatically. [lens: code] [source: https://github.com/open-telemetry/opentelemetry-java-instrumentation/blob/main/instrumentation/logback/logback-appender-1.0/library/README.md]
- Name the MDC and key-value attributes to export explicitly (`mdcAttributesIncluded`, `structuredAttributesIncluded`), because every captured key becomes an exported attribute. [lens: security] [source: https://github.com/open-telemetry/opentelemetry-java-instrumentation/blob/main/instrumentation/logback/logback-appender-1.0/library/README.md]
- Turn console logging off (Logback `ThresholdFilter` OFF) in a Function that runs the agent, because the console output is sent a second time. [lens: observability] [applies: telemetry=agent] [source: https://learn.microsoft.com/en-us/troubleshoot/azure/azure-monitor/app-insights/telemetry/auto-instrumentation-troubleshoot#duplicate-logs]
- Write nothing to stdout or stderr and add no console exporter in a Function on the OpenTelemetry path, because the host captures console output and duplicates it. [lens: observability] [applies: telemetry=otel] [source: https://learn.microsoft.com/en-us/azure/azure-functions/opentelemetry-howto#console-logging]

## Context propagation

- Propagate W3C `traceparent` and `tracestate`, and keep `otel.propagators` at `tracecontext, baggage` unless a downstream needs more, because that is the interoperable format and the Micronaut default. [lens: observability] [source: https://www.w3.org/TR/trace-context/#version-format]
- Put no personal data in `tracestate` or Baggage, and strip Baggage before calls to third parties, because instrumentation copies Baggage into outgoing headers. [lens: security] [source: https://opentelemetry.io/docs/concepts/signals/baggage/]
- Do not trust a sampled flag from an unauthenticated public caller, because an attacker can force tracing overhead. [lens: security] [source: https://www.w3.org/TR/trace-context/#denial-of-service]
- Copy a Baggage entry to a span attribute explicitly when you need it in a query, because Baggage is not attached to spans, metrics or logs. [lens: observability] [source: https://opentelemetry.io/docs/concepts/signals/baggage/]
- Attach the creation context to each message you produce, and on the consumer link the process span to it; make it the parent only when one message is processed alone, because a batch has many producers and a span has one parent. [lens: observability] [source: https://opentelemetry.io/docs/specs/semconv/messaging/messaging-spans/#trace-structure]
- Expect Service Bus trace context in the message application property `Diagnostic-Id` (traceparent format), set by the client library on send, because that is its defined carrier. [lens: observability] [source: https://learn.microsoft.com/en-us/azure/service-bus-messaging/service-bus-end-to-end-tracing]
- Never reuse one `traceparent` across calls in a Function, because the operation id comes from it and reuse merges operations. [lens: observability] [source: https://learn.microsoft.com/en-us/azure/azure-functions/opentelemetry-howto#duplicate-operationid]
- Wrap an executor with `Context.wrap(…)` when you hand work to another thread without the agent, because the current context is thread-local. [lens: code] [source: https://opentelemetry.io/docs/languages/java/api/#context]
- In Micronaut, carry thread-locals such as the MDC across threads with `PropagatedContext`, and into Reactor with `ReactorPropagation.addPropagatedContext`, because the framework propagates only what the propagated context holds. [lens: code] [applies: micronaut>=4] [source: https://docs.micronaut.io/4.10.x/core/]
- Pass an explicit parent to an Azure SDK call with `PARENT_TRACE_CONTEXT_KEY` when the calling thread has no current context, because the SDK otherwise parents on whatever is current. [lens: code] [source: https://github.com/Azure/azure-sdk-for-java/blob/main/sdk/core/azure-core-tracing-opentelemetry/README.md]

## Semantic conventions

- Give HTTP server spans `http.request.method`, `url.path`, `url.scheme`, `http.route` and `http.response.status_code`, and client spans `http.request.method`, `server.address`, `server.port` and `url.full`. [lens: observability] [source: https://opentelemetry.io/docs/specs/semconv/http/http-spans/#http-server-span]
- Strip `user:pass@` from `url.full` and replace signed-URL query values (`sig` and the like) with `REDACTED`, because these attributes are exported as written. [lens: security] [source: https://opentelemetry.io/docs/specs/semconv/http/http-spans/#http-client-span]
- Give a Function invocation span kind SERVER, the function name as its name, `faas.trigger`, `faas.invocation.id` (not `faas.invocation_id`) and `faas.coldstart`; a timer adds `faas.cron` and `faas.invocation.start_time` (not `faas.time`). [lens: observability] [source: https://opentelemetry.io/docs/specs/semconv/faas/faas-spans/]
- Put per-invocation identity (`faas.name`, `cloud.resource_id`) on spans, never on the resource, because one function app hosts many functions in one process. [lens: observability] [source: https://learn.microsoft.com/en-us/azure/azure-functions/opentelemetry-howto#resource-detectors-and-semantic-conventions]
- Set the resource `service.name`, `service.version` and `deployment.environment.name`, and set `OTEL_SERVICE_NAME` for local and container runs of a Function, because without them every app reports as `unknown_service` or `java-function-app`. [lens: observability] [source: https://opentelemetry.io/docs/specs/semconv/resource/service/]

## Micronaut tracing

- Add `micronaut-tracing-opentelemetry-annotation` as an annotation processor when code uses `@NewSpan`, `@ContinueSpan`, `@SpanTag` or `@WithSpan`, because without it no interceptor runs. [lens: code] [source: https://micronaut-projects.github.io/micronaut-tracing/latest/guide/index.html]
- Put `@SpanTag` only on a method that also has `@NewSpan` or `@ContinueSpan`, because otherwise the tag is ignored. [lens: code] [source: https://micronaut-projects.github.io/micronaut-tracing/latest/guide/index.html]
- Import `@WithSpan` and `@SpanAttribute` from `io.opentelemetry.instrumentation.annotations`, not `io.opentelemetry.extension.annotations`, because the package moved. [lens: code] [source: https://micronaut-projects.github.io/micronaut-tracing/latest/guide/index.html]
- Import `micronaut-tracing-bom` at the tracing version when you override it, because a mismatched BOM mixes incompatible OTel artifacts. [lens: code] [source: https://raw.githubusercontent.com/micronaut-projects/micronaut-tracing/8.0.x/src/main/docs/guide/breaks.adoc]
- Add `micronaut-tracing-opentelemetry-http` for HTTP spans and propagation, and set an exporter explicitly, because Micronaut defaults the trace, metric and log exporters to `none`. [lens: observability] [source: https://micronaut-projects.github.io/micronaut-tracing/latest/guide/index.html]
- Exclude health and probe paths with `otel.exclusions`, not `tracing.exclusions`, because the OTel module reads only `otel.exclusions`. [lens: observability] [source: https://micronaut-projects.github.io/micronaut-tracing/latest/guide/index.html]
- Capture only named headers with `otel.http.{client,server}.{request,response}-headers`, never authorization or cookie headers, because captured headers become span attributes. [lens: security] [source: https://micronaut-projects.github.io/micronaut-tracing/latest/guide/index.html]
- Run either the Java agent or `micronaut-tracing-opentelemetry` in one service, never both, because both instrument the same calls and every span is doubled. [lens: observability] [source: https://micronaut-projects.github.io/micronaut-tracing/latest/guide/index.html]

## Azure Functions telemetry path

- On the agent path, set `APPLICATIONINSIGHTS_ENABLE_AGENT=true`, and remove the old `XDT_MicrosoftApplicationInsights_Java` and `ApplicationInsightsAgent_EXTENSION_VERSION` settings, because apps that keep them start slowly. [lens: observability] [applies: telemetry=agent] [source: https://learn.microsoft.com/en-us/troubleshoot/azure/azure-monitor/app-insights/telemetry/auto-instrumentation-troubleshoot#slow-startup-times]
- On the OpenTelemetry path, set `"telemetryMode": "OpenTelemetry"` in `host.json`, `APPLICATIONINSIGHTS_CONNECTION_STRING` and `JAVA_APPLICATIONINSIGHTS_ENABLE_TELEMETRY=true`, and add `azure-functions-java-opentelemetry` (plus `azure-monitor-opentelemetry-autoconfigure` for Application Insights), because the worker then streams its own telemetry and the host does not duplicate it. [lens: observability] [applies: telemetry=otel] [source: https://learn.microsoft.com/en-us/azure/azure-functions/opentelemetry-howto#configure-application-settings]
- On the OpenTelemetry path, add no second request instrumentation (an Azure Monitor distro) in the worker, because the same request is then reported twice. [lens: observability] [applies: telemetry=otel] [source: https://learn.microsoft.com/en-us/azure/azure-functions/opentelemetry-howto#duplicate-request-telemetry]
- On the OpenTelemetry path, filter worker logs with OTel settings, not `host.json`, because `host.json` filters reach only the host process. [lens: observability] [applies: telemetry=otel] [source: https://learn.microsoft.com/en-us/azure/azure-functions/opentelemetry-howto#log-filtering]
- On the OpenTelemetry path, run unit tests with `-Dotel.traces.exporter=none`, `-Dotel.metrics.exporter=none` and `-Dotel.logs.exporter=none`, because tests otherwise export telemetry. [lens: code] [applies: telemetry=otel] [source: https://learn.microsoft.com/en-us/azure/azure-functions/opentelemetry-howto#considerations-for-opentelemetry]
- Use `APPLICATIONINSIGHTS_CONNECTION_STRING`, never together with `APPINSIGHTS_INSTRUMENTATIONKEY`, and `APPLICATIONINSIGHTS_AUTHENTICATION_STRING` for Entra authentication. [lens: security] [source: https://learn.microsoft.com/en-us/azure/azure-functions/functions-app-settings#applicationinsights_connection_string]

## Sampling

- On the host path, keep `logging.applicationInsights.samplingSettings.excludedTypes` at `Request;Exception` in `host.json`, because host sampling is on by default and drops invocations and failures. This setting does nothing on the agent or OpenTelemetry path. [lens: observability] [applies: telemetry=host] [source: https://learn.microsoft.com/en-us/azure/azure-functions/functions-host-json#applicationinsights]
- On the agent path, state the sampling choice in `applicationinsights.json`; to keep every request set `sampling.percentage` to `100`, because since agent 3.4.0 the default is about 5 requests per second. Use only percentages close to 100/N (100, 50, 33.333, 25). [lens: observability] [applies: telemetry=agent] [source: https://learn.microsoft.com/en-us/azure/azure-monitor/app/opentelemetry-configuration]
- Write sampling overrides only on attributes present when the span starts (route, method, messaging destination), never on status code or duration, because those are set later and the override never matches; a sampler cannot keep only failed requests. [lens: observability] [applies: telemetry=agent] [source: https://learn.microsoft.com/en-us/azure/azure-monitor/app/java-standalone-config#sampling-overrides]
- Use `telemetryType` in sampling overrides, not `telemetryKind`. [lens: observability] [applies: telemetry=agent] [source: https://learn.microsoft.com/en-us/azure/azure-monitor/app/java-standalone-config#sampling-overrides]
- Expect logs inside an unsampled request to be dropped with it, and a Function request not to be recorded when its caller did not sample, because sampling is per trace and follows the parent. [lens: observability] [source: https://learn.microsoft.com/en-us/azure/azure-functions/opentelemetry-howto#missing-request-telemetry]

## Not yet verified

- Messaging spans: name `{messaging.operation.name} {destination}`; for Service Bus set `messaging.system.name="azure.servicebus"`, settle operations `complete|abandon|dead_letter|defer|delete`, `azure.servicebus.message.delivery_count`. These conventions have Development status and older instrumentation emits `messaging.system`; report as a Note until the repo pins its semantic-convention version. [lens: observability] [source: https://opentelemetry.io/docs/specs/semconv/messaging/azure-messaging/]
- Record exceptions as log records rather than span events (`OTEL_SEMCONV_EXCEPTION_SIGNAL_OPT_IN=logs`), because the span-event convention is deprecated. Development status; report as a Note until the version is pinned. [lens: observability] [source: https://opentelemetry.io/docs/specs/semconv/exceptions/exceptions-spans/]

---
paths:
  - "**/host.json"
  - "**/local.settings.json"
  - "**/function.json"
  - "**/*Function*.java"
  - "**/src/main/java/**/functions/**"
  - "**/pom.xml"
  - "**/applicationinsights.json"
  - "**/*.tf"
applyTo: "**/host.json,**/local.settings.json,**/function.json,**/*Function*.java,**/src/main/java/**/functions/**,**/pom.xml,**/applicationinsights.json,**/*.tf"
---
# Azure Functions

## Java version

- Keep `<javaVersion>` in the `azure-functions-maven-plugin` `<runtime>`, `java.version` in `pom.xml` and the Java version in Terraform equal, because Azure runs the version in `pom.xml` and the three must agree.
- Use Java 21 or 25 for a new function app, because Java 25 is GA on Functions (supported until May 2029) and Java 21 is supported until September 2028.
- On Consumption (Linux): never move a Linux Consumption app to Java 25, because Java 21 is the last Java version on Linux Consumption; Java 25 needs Flex Consumption, Premium, Dedicated or Windows Consumption.
- On Consumption (Linux): never host a Micronaut 5 function on Linux Consumption, because Micronaut 5 needs Java 25 and Linux Consumption stops at Java 21.
- On Flex Consumption: set the Java version in `functionAppConfig.runtime`, and never set `FUNCTIONS_WORKER_RUNTIME`, `FUNCTIONS_EXTENSION_VERSION`, `WEBSITE_RUN_FROM_PACKAGE`, `WEBSITE_CONTENTSHARE`, `properties.javaVersion` or `alwaysOn`, because Flex Consumption deprecates these settings.

## Hosting plan

- Host a new serverless app on Flex Consumption, not Linux Consumption, because Linux Consumption is legacy, gets no new language versions, and retires on 2028-09-30.
- On Flex Consumption: use the Blob trigger only with the Event Grid source and never set `WEBSITE_TIME_ZONE` or `TZ`, because Flex Consumption supports neither the polling Blob trigger nor a time zone setting.

## Timeouts

- Set an explicit `functionTimeout` in `host.json` and never `-1`, because a fixed upper bound is recommended. The default is 30 minutes on Flex Consumption, Premium and Dedicated.
- On Consumption (Windows): keep `functionTimeout` at 10 minutes or less and move longer work to a queue, because Consumption defaults to 5 minutes and stops at 10.
- On Consumption (Linux): keep `functionTimeout` at 10 minutes or less and move longer work to a queue, because Consumption defaults to 5 minutes and stops at 10.
- On a Dedicated (App Service) plan: turn on Always On when a function runs longer than the default timeout, because an unbounded timeout on Dedicated needs Always On.
- Return an HTTP response within 230 seconds and move longer work to a queue, because the load balancer idle timeout ends the request on every plan, whatever the function timeout is.

## Deployment and rollback

- On Flex Consumption: roll back by redeploying the previous package, and do not add a deployment slot, because Flex Consumption has no slots (it uses the rolling-update site update strategy, in preview).
- On Premium: deploy through a staging slot and roll back by swapping back, because Premium gives 3 slots per app.
- On a Dedicated (App Service) plan: deploy through a staging slot and roll back by swapping back, because Dedicated gives 1 to 20 slots per app, by tier.
- On Consumption (Windows): deploy through a staging slot and roll back by swapping back, because Consumption gives 2 slots per app.
- On Azure Container Apps: roll back by redeploying the previous image, and do not add a deployment slot, because Container Apps hosting has no slots.

## JVM options

- On Consumption (Windows): pass JVM options in the `languageWorkers__java__arguments` app setting, not in code, because the worker reads that setting on Consumption. The setting increases cold start.
- On Consumption (Linux): pass JVM options in the `languageWorkers__java__arguments` app setting, not in code, because the worker reads that setting on Consumption. The setting increases cold start.
- On Premium: pass JVM options in the `JAVA_OPTS` app setting, not in code, because the worker reads that setting on Premium.
- On a Dedicated (App Service) plan: pass JVM options in the `JAVA_OPTS` app setting, not in code, because the worker reads that setting on Dedicated.

## Triggers and delivery

- Make every queue and event trigger handler idempotent, because Functions delivers at least once: check what happens if the handler runs twice, or stops at any line.
- Derive the idempotency key from the intent (an immutable id in the message), never from the attempt (a new UUID or a timestamp), and claim it with a unique constraint, not a check followed by an act, because a key per attempt makes every redelivery a new effect and a check-then-act races.
- Keep idempotency keys longer than the longest redelivery path, including a poison or dead-letter queue replayed later, because a key that expires first lets the replay run the effect again.
- Put a top-level try/catch in each Event Hubs function body, because an unhandled exception still advances the checkpoint and the event is lost.
- Use `@FixedDelayRetry` or `@ExponentialBackoffRetry` only on Timer, Event Hubs, Kafka or Cosmos DB triggers, and the extension's own retry and poison queue for Queue, Service Bus and Blob, because only those four triggers support runtime retry policies.
- Never set `maxRetryCount = -1` on an Event Hubs trigger, because Event Hubs writes no checkpoint until the retry ends, so the partition stops.
- Validate data before an output binding, or use the client SDK when you must handle its errors, because you cannot catch an error from an output binding.

## HTTP and security

- Set `extensions.http.routePrefix` to `""` in `host.json` (or use `micronaut.server.context-path`), because Azure adds the `api` prefix by default and Micronaut routes then do not match.

## Configuration

- Override `host.json` per environment with `AzureFunctionsJobHost__path__to__setting` app settings, not by editing `host.json`, because a local edit to `host.json` gets deployed.

## Telemetry

- With `telemetryMode: OpenTelemetry`: run unit tests with `-Dotel.traces.exporter=none`, `-Dotel.metrics.exporter=none` and `-Dotel.logs.exporter=none`, because tests otherwise export telemetry.

## Security

### HTTP and security

- Never use `authLevel = AuthorizationLevel.ANONYMOUS` on an HTTP trigger unless another layer authenticates the caller, because ANONYMOUS lets every caller in.
- Back a rate limiter with a shared store, never an in-memory counter, because a function app scales out and in-memory limits become `max × instances` or never fire.
- Never commit `local.settings.json`, because it holds connection strings and is not published with the app.

### Telemetry path

- Use `APPLICATIONINSIGHTS_CONNECTION_STRING`, never together with `APPINSIGHTS_INSTRUMENTATIONKEY`, and `APPLICATIONINSIGHTS_AUTHENTICATION_STRING` for Entra authentication.

## Observability

### Telemetry

- Choose one telemetry path and record it in the profile (`telemetry=host|agent|otel`); its setup rules follow; sampling and the rest are in the `otel*.md` rules, because each path is configured differently and two paths at once duplicate telemetry.
- With host-only telemetry: write logs through `ExecutionContext.getLogger()` (or the Micronaut-injected `java.util.logging.Logger`), because those logs carry the invocation id into Application Insights.
- Keep the host `logLevel` at `Information` or lower for non-user categories, because dependencies are logged at Information and disappear at Warning.
- Carry the correlation id (and the entry point that started the run) in the queue message metadata when one function enqueues work for another, because the trace and the log trail stop at a queue that does not carry them.

### Telemetry path

- With the Application Insights Java agent: set `APPLICATIONINSIGHTS_ENABLE_AGENT=true`, and remove the old `XDT_MicrosoftApplicationInsights_Java` and `ApplicationInsightsAgent_EXTENSION_VERSION` settings, because apps that keep them start slowly.
- With `telemetryMode: OpenTelemetry`: set `"telemetryMode": "OpenTelemetry"` in `host.json`, `APPLICATIONINSIGHTS_CONNECTION_STRING` and `JAVA_APPLICATIONINSIGHTS_ENABLE_TELEMETRY=true`, and add `azure-functions-java-opentelemetry` (plus `azure-monitor-opentelemetry-autoconfigure` for Application Insights), because the worker then streams its own telemetry and the host does not duplicate it.
- With `telemetryMode: OpenTelemetry`: add no second request instrumentation (an Azure Monitor distro) in the worker, because the same request is then reported twice.
- With `telemetryMode: OpenTelemetry`: filter worker logs with OTel settings, not `host.json`, because `host.json` filters reach only the host process.

## Not yet verified

- On Flex Consumption: Flex Consumption names no app setting for JVM options (`JAVA_OPTS` and `languageWorkers__java__arguments` are documented for other plans only). Report a JVM option on Flex as a Note until the setting is verified.

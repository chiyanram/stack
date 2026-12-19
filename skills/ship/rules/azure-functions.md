# Azure Functions pack

Load when: `**/host.json`, `**/local.settings.json`, `**/function.json`, `**/*Function*.java`, `**/src/main/java/**/functions/**`, `**/pom.xml`, `**/applicationinsights.json`, `**/*.tf`.

Apply a rule only when its `applies` tag matches the repo profile's `stack:` line. A rule with no `applies` tag holds for every version. When a version is unknown, apply only the untagged rules and add the Note "version unknown: N version rules skipped". Each reviewer applies only the rules tagged with its lens.

## Java version

- Keep `<javaVersion>` in the `azure-functions-maven-plugin` `<runtime>`, `java.version` in `pom.xml` and the Java version in Terraform equal, because Azure runs the version in `pom.xml` and the three must agree. [lens: code] [source: https://learn.microsoft.com/en-us/azure/azure-functions/functions-reference-java#specify-the-deployment-version]
- Use Java 21 or 25 for a new function app, because Java 25 is GA on Functions (supported until May 2029) and Java 21 is supported until September 2028. [lens: code] [source: https://learn.microsoft.com/en-us/azure/azure-functions/supported-languages#languages-by-runtime-version]
- Never move a Linux Consumption app to Java 25, because Java 21 is the last Java version on Linux Consumption; Java 25 needs Flex Consumption, Premium, Dedicated or Windows Consumption. [lens: code] [applies: java>=25, plan=consumption-linux] [source: https://learn.microsoft.com/en-us/azure/azure-functions/supported-languages#languages-by-runtime-version]
- Never host a Micronaut 5 function on Linux Consumption, because Micronaut 5 needs Java 25 and Linux Consumption stops at Java 21. [lens: code] [applies: micronaut>=5, plan=consumption-linux] [source: https://micronaut.io/2026/05/20/micronaut-framework-5-0-0-released/]
- Plan the upgrade of a function app on Java 8, 11 or 17, because their support on Functions ends 2027-09-01 and the notice says to upgrade to Java 25. [lens: code] [applies: java<21] [source: https://azure.microsoft.com/updates?id=568586]
- Set the Java version in `functionAppConfig.runtime`, and never set `FUNCTIONS_WORKER_RUNTIME`, `FUNCTIONS_EXTENSION_VERSION`, `WEBSITE_RUN_FROM_PACKAGE`, `WEBSITE_CONTENTSHARE`, `properties.javaVersion` or `alwaysOn`, because Flex Consumption deprecates these settings. [lens: code] [applies: plan=flex] [source: https://learn.microsoft.com/en-us/azure/azure-functions/functions-app-settings#flex-consumption-plan-deprecations]

## Hosting plan

- Host a new serverless app on Flex Consumption, not Linux Consumption, because Linux Consumption is legacy, gets no new language versions, and retires on 2028-09-30. [lens: code] [source: https://learn.microsoft.com/en-us/azure/azure-functions/functions-scale#operating-system-support]
- Use the Blob trigger only with the Event Grid source and never set `WEBSITE_TIME_ZONE` or `TZ`, because Flex Consumption supports neither the polling Blob trigger nor a time zone setting. [lens: code] [applies: plan=flex] [source: https://learn.microsoft.com/en-us/azure/azure-functions/flex-consumption-plan#considerations]

## Timeouts

- Set an explicit `functionTimeout` in `host.json` and never `-1`, because a fixed upper bound is recommended. The default is 30 minutes on Flex Consumption, Premium and Dedicated. [lens: code] [source: https://learn.microsoft.com/en-us/azure/azure-functions/functions-host-json#functiontimeout]
- Keep `functionTimeout` at 10 minutes or less and move longer work to a queue, because Consumption defaults to 5 minutes and stops at 10. [lens: code] [applies: plan=consumption-windows] [source: https://learn.microsoft.com/en-us/azure/azure-functions/functions-scale#timeout]
- Keep `functionTimeout` at 10 minutes or less and move longer work to a queue, because Consumption defaults to 5 minutes and stops at 10. [lens: code] [applies: plan=consumption-linux] [source: https://learn.microsoft.com/en-us/azure/azure-functions/functions-scale#timeout]
- Turn on Always On when a function runs longer than the default timeout, because an unbounded timeout on Dedicated needs Always On. [lens: code] [applies: plan=dedicated] [source: https://learn.microsoft.com/en-us/azure/azure-functions/functions-scale#timeout]
- Return an HTTP response within 230 seconds and move longer work to a queue, because the load balancer idle timeout ends the request on every plan, whatever the function timeout is. [lens: code] [source: https://learn.microsoft.com/en-us/azure/azure-functions/functions-scale#timeout]

## Deployment and rollback

- Roll back by redeploying the previous package, and do not add a deployment slot, because Flex Consumption has no slots (it uses the rolling-update site update strategy, in preview). [lens: code] [applies: plan=flex] [source: https://learn.microsoft.com/en-us/azure/azure-functions/flex-consumption-plan#considerations]
- Deploy through a staging slot and roll back by swapping back, because Premium gives 3 slots per app. [lens: code] [applies: plan=premium] [source: https://learn.microsoft.com/en-us/azure/azure-functions/functions-scale#service-limits]
- Deploy through a staging slot and roll back by swapping back, because Dedicated gives 1 to 20 slots per app, by tier. [lens: code] [applies: plan=dedicated] [source: https://learn.microsoft.com/en-us/azure/azure-functions/functions-scale#service-limits]
- Deploy through a staging slot and roll back by swapping back, because Consumption gives 2 slots per app. [lens: code] [applies: plan=consumption-windows] [source: https://learn.microsoft.com/en-us/azure/azure-functions/functions-scale#service-limits]
- Roll back by redeploying the previous image, and do not add a deployment slot, because Container Apps hosting has no slots. [lens: code] [applies: plan=container-apps] [source: https://learn.microsoft.com/en-us/azure/azure-functions/functions-scale#service-limits]

## JVM options

- Pass JVM options in the `languageWorkers__java__arguments` app setting, not in code, because the worker reads that setting on Consumption. The setting increases cold start. [lens: code] [applies: plan=consumption-windows] [source: https://learn.microsoft.com/en-us/azure/azure-functions/functions-reference-java#customize-jvm]
- Pass JVM options in the `languageWorkers__java__arguments` app setting, not in code, because the worker reads that setting on Consumption. The setting increases cold start. [lens: code] [applies: plan=consumption-linux] [source: https://learn.microsoft.com/en-us/azure/azure-functions/functions-reference-java#customize-jvm]
- Pass JVM options in the `JAVA_OPTS` app setting, not in code, because the worker reads that setting on Premium. [lens: code] [applies: plan=premium] [source: https://learn.microsoft.com/en-us/azure/azure-functions/functions-reference-java#customize-jvm]
- Pass JVM options in the `JAVA_OPTS` app setting, not in code, because the worker reads that setting on Dedicated. [lens: code] [applies: plan=dedicated] [source: https://learn.microsoft.com/en-us/azure/azure-functions/functions-reference-java#customize-jvm]

## Triggers and delivery

- Make every queue and event trigger handler idempotent, because Functions delivers at least once: check what happens if the handler runs twice, or stops at any line. [lens: code] [source: https://learn.microsoft.com/en-us/azure/azure-functions/functions-reliable-event-processing#nonexception-errors]
- Derive the idempotency key from the intent (an immutable id in the message), never from the attempt (a new UUID or a timestamp), and claim it with a unique constraint, not a check followed by an act, because a key per attempt makes every redelivery a new effect and a check-then-act races. [lens: code] [source: https://github.com/addyosmani/agent-skills/blob/e997ac5b9a74eab332d5e9793bb38a38c8cfdd74/skills/api-and-interface-design/SKILL.md#L160-L192]
- Keep idempotency keys longer than the longest redelivery path, including a poison or dead-letter queue replayed later, because a key that expires first lets the replay run the effect again. [lens: code] [source: https://github.com/addyosmani/agent-skills/blob/e997ac5b9a74eab332d5e9793bb38a38c8cfdd74/skills/api-and-interface-design/SKILL.md#L217]
- Put a top-level try/catch in each Event Hubs function body, because an unhandled exception still advances the checkpoint and the event is lost. [lens: code] [source: https://learn.microsoft.com/en-us/azure/azure-functions/functions-reliable-event-processing#handling-exceptions]
- Use `@FixedDelayRetry` or `@ExponentialBackoffRetry` only on Timer, Event Hubs, Kafka or Cosmos DB triggers, and the extension's own retry and poison queue for Queue, Service Bus and Blob, because only those four triggers support runtime retry policies. [lens: code] [source: https://learn.microsoft.com/en-us/azure/azure-functions/functions-bindings-error-pages#retries]
- Never set `maxRetryCount = -1` on an Event Hubs trigger, because Event Hubs writes no checkpoint until the retry ends, so the partition stops. [lens: code] [source: https://learn.microsoft.com/en-us/azure/azure-functions/functions-bindings-error-pages#retry-policies]
- Validate data before an output binding, or use the client SDK when you must handle its errors, because you cannot catch an error from an output binding. [lens: code] [source: https://learn.microsoft.com/en-us/azure/azure-functions/functions-bindings-error-pages#handling-errors]

## HTTP and security

- Never use `authLevel = AuthorizationLevel.ANONYMOUS` on an HTTP trigger unless another layer authenticates the caller, because ANONYMOUS lets every caller in. [lens: security] [source: https://micronaut-projects.github.io/micronaut-azure/latest/guide/#azureHttpFunctions]
- Back a rate limiter with a shared store, never an in-memory counter, because a function app scales out and in-memory limits become `max × instances` or never fire. [lens: security] [source: https://github.com/addyosmani/agent-skills/blob/e997ac5b9a74eab332d5e9793bb38a38c8cfdd74/skills/security-and-hardening/SKILL.md#L123]
- Never commit `local.settings.json`, because it holds connection strings and is not published with the app. [lens: security] [source: https://learn.microsoft.com/en-us/azure/azure-functions/functions-host-json#override-hostjson-values]
- Set `extensions.http.routePrefix` to `""` in `host.json` (or use `micronaut.server.context-path`), because Azure adds the `api` prefix by default and Micronaut routes then do not match. [lens: code] [source: https://micronaut-projects.github.io/micronaut-azure/latest/guide/#routePrefix]

## Configuration

- Override `host.json` per environment with `AzureFunctionsJobHost__path__to__setting` app settings, not by editing `host.json`, because a local edit to `host.json` gets deployed. [lens: code] [source: https://learn.microsoft.com/en-us/azure/azure-functions/functions-host-json#override-hostjson-values]

## Telemetry

- Choose one telemetry path and record it in the profile (`telemetry=host|agent|otel`); its setup rules follow; sampling and the rest are in `observability-otel.md`, because each path is configured differently and two paths at once duplicate telemetry. [lens: observability] [source: https://learn.microsoft.com/en-us/azure/azure-functions/opentelemetry-howto]
- Write logs through `ExecutionContext.getLogger()` (or the Micronaut-injected `java.util.logging.Logger`), because those logs carry the invocation id into Application Insights. [lens: observability] [applies: telemetry=host] [source: https://learn.microsoft.com/en-us/azure/azure-functions/functions-reference-java#logger]
- Keep the host `logLevel` at `Information` or lower for non-user categories, because dependencies are logged at Information and disappear at Warning. [lens: observability] [source: https://learn.microsoft.com/en-us/azure/azure-functions/functions-monitoring#dependencies]
- Carry the correlation id (and the entry point that started the run) in the queue message metadata when one function enqueues work for another, because the trace and the log trail stop at a queue that does not carry them. [lens: observability] [source: https://github.com/addyosmani/agent-skills/blob/e997ac5b9a74eab332d5e9793bb38a38c8cfdd74/skills/observability-and-instrumentation/SKILL.md#L79-L104]

### Telemetry path

- On the agent path, set `APPLICATIONINSIGHTS_ENABLE_AGENT=true`, and remove the old `XDT_MicrosoftApplicationInsights_Java` and `ApplicationInsightsAgent_EXTENSION_VERSION` settings, because apps that keep them start slowly. [lens: observability] [applies: telemetry=agent] [source: https://learn.microsoft.com/en-us/troubleshoot/azure/azure-monitor/app-insights/telemetry/auto-instrumentation-troubleshoot#slow-startup-times]
- On the OpenTelemetry path, set `"telemetryMode": "OpenTelemetry"` in `host.json`, `APPLICATIONINSIGHTS_CONNECTION_STRING` and `JAVA_APPLICATIONINSIGHTS_ENABLE_TELEMETRY=true`, and add `azure-functions-java-opentelemetry` (plus `azure-monitor-opentelemetry-autoconfigure` for Application Insights), because the worker then streams its own telemetry and the host does not duplicate it. [lens: observability] [applies: telemetry=otel] [source: https://learn.microsoft.com/en-us/azure/azure-functions/opentelemetry-howto#configure-application-settings]
- On the OpenTelemetry path, add no second request instrumentation (an Azure Monitor distro) in the worker, because the same request is then reported twice. [lens: observability] [applies: telemetry=otel] [source: https://learn.microsoft.com/en-us/azure/azure-functions/opentelemetry-howto#duplicate-request-telemetry]
- On the OpenTelemetry path, filter worker logs with OTel settings, not `host.json`, because `host.json` filters reach only the host process. [lens: observability] [applies: telemetry=otel] [source: https://learn.microsoft.com/en-us/azure/azure-functions/opentelemetry-howto#log-filtering]
- On the OpenTelemetry path, run unit tests with `-Dotel.traces.exporter=none`, `-Dotel.metrics.exporter=none` and `-Dotel.logs.exporter=none`, because tests otherwise export telemetry. [lens: code] [applies: telemetry=otel] [source: https://learn.microsoft.com/en-us/azure/azure-functions/opentelemetry-howto#considerations-for-opentelemetry]
- Use `APPLICATIONINSIGHTS_CONNECTION_STRING`, never together with `APPINSIGHTS_INSTRUMENTATIONKEY`, and `APPLICATIONINSIGHTS_AUTHENTICATION_STRING` for Entra authentication. [lens: security] [source: https://learn.microsoft.com/en-us/azure/azure-functions/functions-app-settings#applicationinsights_connection_string]

## Not yet verified

- Flex Consumption names no app setting for JVM options (`JAVA_OPTS` and `languageWorkers__java__arguments` are documented for other plans only). Report a JVM option on Flex as a Note until the setting is verified. [lens: code] [applies: plan=flex] [source: https://learn.microsoft.com/en-us/azure/azure-functions/functions-app-settings#java_opts]

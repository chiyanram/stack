# Rule sources

Where each rule in the native rule files comes from, by file and heading. Not installed and not loaded by any agent. `operator` means the human's own rule. Old-format packs keep their `[source: …]` tags until they move to this format.

## gradle.md

- Micronaut plugin: <https://micronaut-projects.github.io/micronaut-gradle-plugin/latest/#_selecting_the_micronaut_platform_version>
- Wrapper: <https://docs.gradle.org/current/userguide/gradle_wrapper.html#sec:upgrading_wrapper>
- Security: <https://docs.gradle.org/current/userguide/gradle_wrapper.html#wrapper_checksum_verification>
- Dependency locking: <https://docs.gradle.org/current/userguide/dependency_locking.html#fine_tuning_dependency_locking_behaviour_with_lock_mode>, <https://docs.gradle.org/current/userguide/dependency_locking.html#sec:understanding_the_locking_mechanism_during_dependency_resolution>, <https://docs.gradle.org/current/userguide/dependency_locking.html#lock_all_configurations_in_one_build_execution>

## testing.md

- Build and versions: <https://github.com/micronaut-projects/micronaut-test/releases/tag/v5.0.0>, <https://micronaut-projects.github.io/micronaut-test/latest/guide/#settingUpJUnit5>, <https://docs.junit.org/6.0.0/release-notes/#v6.0.0-overall-deprecations-and-breaking-changes>, <https://docs.junit.org/6.0.0/release-notes/#v6.0.0-junit-platform-deprecations-and-breaking-changes>, <https://docs.junit.org/6.0.0/release-notes/#v6.0.0-junit-vintage-deprecations-and-breaking-changes>
- Test value and shape: operator, <https://github.com/cursor/plugins/blob/d42aff08/pstack/skills/principle-test-behavior-not-implementation/SKILL.md>
- Unit: <https://docs.junit.org/5.11.4/user-guide/index.html#writing-tests-classes-and-methods>, <https://github.com/addyosmani/agent-skills/blob/e997ac5b9a74eab332d5e9793bb38a38c8cfdd74/references/testing-patterns.md#L114-L123>, <https://micronaut-projects.github.io/micronaut-test/latest/guide/#junit5MockingCollaborators>, <https://openjdk.org/jeps/451>, <https://assertj.github.io/doc/#assertj-core-exception-assertions>, <https://docs.junit.org/5.11.4/user-guide/index.html#writing-tests-built-in-extensions-TempDirectory>, <https://docs.junit.org/5.14.5/writing-tests/timeouts.html#default-timeouts>, <https://micronaut-projects.github.io/micronaut-test/latest/guide/#junit5TransactionSemantics>, <https://micronaut-projects.github.io/micronaut-test/latest/guide/#junit5ParallelExecution>

## testcontainers.md

- Containers: <https://java.testcontainers.org/modules/docker_compose/#composecontainer-vs-dockercomposecontainer>, <https://micronaut-projects.github.io/micronaut-test-resources/latest/guide/#quickStart>, <https://java.testcontainers.org/test_framework_integration/junit_5/#limitations>, <https://java.testcontainers.org/modules/docker_compose/#accessing-a-container>, <https://java.testcontainers.org/modules/docker_compose/#wait-strategies-and-startup-timeouts>, <https://java.testcontainers.org/test_framework_integration/junit_5/#extension>, <https://java.testcontainers.org/test_framework_integration/junit_5/#adding-testcontainers-junit-5-support-to-your-project-dependencies>, <https://java.testcontainers.org/features/reuse/>
- Not yet verified: <https://java.testcontainers.org/modules/docker_compose/#example>

## java-micronaut.md

- Serialization and validation: <https://micronaut-projects.github.io/micronaut-serialization/latest/guide/#quickStart>, <https://micronaut-projects.github.io/micronaut-serialization/latest/guide/>, <https://docs.micronaut.io/5.2.x/core/#core-breaks>, <https://micronaut-projects.github.io/micronaut-validation/latest/guide/#dataClassesValidation>, <https://micronaut-projects.github.io/micronaut-validation/latest/guide/>, operator, <https://micronaut-projects.github.io/micronaut-validation/latest/guide/#methodsValidation>
- Namespaces and nullability: <https://micronaut-projects.github.io/micronaut-validation/latest/guide/>, <https://docs.micronaut.io/5.2.x/core/#core-breaks>
- Threads: <https://docs.micronaut.io/4.10.x/http/#http-atBlocking>, <https://docs.micronaut.io/5.2.x/core/#core-breaks>, <https://openjdk.org/jeps/506>, <https://openjdk.org/jeps/505>
- Injection and configuration: <https://docs.micronaut.io/4.10.x/core/#core-fieldInjection>, <https://docs.micronaut.io/4.10.x/core/#core-configurationProperties>, <https://docs.micronaut.io/5.2.x/core/#core-breaks>, <https://micronaut.io/2026/05/20/micronaut-framework-5-0-0-released/>
- HTTP: <https://docs.micronaut.io/4.10.x/http/#http-_client_specific_configuration>, <https://docs.micronaut.io/4.10.x/core/#core-_exceptionhandler_with_pojo_response_type_no_longer_results_in_an_error_response>
- Build and language level: <https://github.com/micronaut-projects/micronaut-core/wiki/Update-to-Micronaut-5#gradle-applications>, <https://micronaut.io/2026/04/27/micronaut-framework-5-0-with-java-25-baseline/>
- Security: <https://micronaut-projects.github.io/micronaut-validation/latest/guide/#methodsValidation>, <https://docs.micronaut.io/4.10.x/core/#core-_secrets_and_sensitive_configuration>, <https://docs.micronaut.io/5.2.x/core/#core-breaks>, <https://github.com/micronaut-projects/micronaut-core/wiki/Update-to-Micronaut-5#security>
- Not yet verified: <https://github.com/FasterXML/jackson/blob/main/jackson3/MIGRATING_TO_JACKSON_3.md>

## java-style.md

- Structural: operator
- Formatting: operator
- Taste: operator

## azure-functions.md

- Java version: <https://learn.microsoft.com/en-us/azure/azure-functions/functions-reference-java#specify-the-deployment-version>, <https://learn.microsoft.com/en-us/azure/azure-functions/supported-languages#languages-by-runtime-version>, <https://micronaut.io/2026/05/20/micronaut-framework-5-0-0-released/>, <https://learn.microsoft.com/en-us/azure/azure-functions/functions-app-settings#flex-consumption-plan-deprecations>
- Hosting plan: <https://learn.microsoft.com/en-us/azure/azure-functions/functions-scale#operating-system-support>, <https://learn.microsoft.com/en-us/azure/azure-functions/flex-consumption-plan#considerations>
- Timeouts: <https://learn.microsoft.com/en-us/azure/azure-functions/functions-host-json#functiontimeout>, <https://learn.microsoft.com/en-us/azure/azure-functions/functions-scale#timeout>
- Deployment and rollback: <https://learn.microsoft.com/en-us/azure/azure-functions/flex-consumption-plan#considerations>, <https://learn.microsoft.com/en-us/azure/azure-functions/functions-scale#service-limits>
- JVM options: <https://learn.microsoft.com/en-us/azure/azure-functions/functions-reference-java#customize-jvm>
- Triggers and delivery: <https://learn.microsoft.com/en-us/azure/azure-functions/functions-reliable-event-processing#nonexception-errors>, <https://github.com/addyosmani/agent-skills/blob/e997ac5b9a74eab332d5e9793bb38a38c8cfdd74/skills/api-and-interface-design/SKILL.md#L160-L192>, <https://github.com/addyosmani/agent-skills/blob/e997ac5b9a74eab332d5e9793bb38a38c8cfdd74/skills/api-and-interface-design/SKILL.md#L217>, <https://learn.microsoft.com/en-us/azure/azure-functions/functions-reliable-event-processing#handling-exceptions>, <https://learn.microsoft.com/en-us/azure/azure-functions/functions-bindings-error-pages#retries>, <https://learn.microsoft.com/en-us/azure/azure-functions/functions-bindings-error-pages#retry-policies>, <https://learn.microsoft.com/en-us/azure/azure-functions/functions-bindings-error-pages#handling-errors>
- HTTP and security: <https://micronaut-projects.github.io/micronaut-azure/latest/guide/#routePrefix>
- Configuration: <https://learn.microsoft.com/en-us/azure/azure-functions/functions-host-json#override-hostjson-values>
- Telemetry: <https://learn.microsoft.com/en-us/azure/azure-functions/opentelemetry-howto#considerations-for-opentelemetry>
- Security: <https://micronaut-projects.github.io/micronaut-azure/latest/guide/#azureHttpFunctions>, <https://github.com/addyosmani/agent-skills/blob/e997ac5b9a74eab332d5e9793bb38a38c8cfdd74/skills/security-and-hardening/SKILL.md#L123>, <https://learn.microsoft.com/en-us/azure/azure-functions/functions-host-json#override-hostjson-values>, <https://learn.microsoft.com/en-us/azure/azure-functions/functions-app-settings#applicationinsights_connection_string>
- Observability: <https://learn.microsoft.com/en-us/azure/azure-functions/opentelemetry-howto>, <https://learn.microsoft.com/en-us/azure/azure-functions/functions-reference-java#logger>, <https://learn.microsoft.com/en-us/azure/azure-functions/functions-monitoring#dependencies>, <https://github.com/addyosmani/agent-skills/blob/e997ac5b9a74eab332d5e9793bb38a38c8cfdd74/skills/observability-and-instrumentation/SKILL.md#L79-L104>, <https://learn.microsoft.com/en-us/troubleshoot/azure/azure-monitor/app-insights/telemetry/auto-instrumentation-troubleshoot#slow-startup-times>, <https://learn.microsoft.com/en-us/azure/azure-functions/opentelemetry-howto#configure-application-settings>, <https://learn.microsoft.com/en-us/azure/azure-functions/opentelemetry-howto#duplicate-request-telemetry>, <https://learn.microsoft.com/en-us/azure/azure-functions/opentelemetry-howto#log-filtering>
- Not yet verified: <https://learn.microsoft.com/en-us/azure/azure-functions/functions-app-settings#java_opts>

## otel.md

- Observability: operator

## otel-tracing.md

- Code: <https://opentelemetry.io/docs/languages/java/api/#context>, <https://opentelemetry.io/docs/zero-code/java/agent/annotations/>, <https://micronaut-projects.github.io/micronaut-tracing/latest/guide/index.html>, <https://raw.githubusercontent.com/micronaut-projects/micronaut-tracing/8.0.x/src/main/docs/guide/breaks.adoc>
- Security: <https://opentelemetry.io/docs/specs/semconv/general/recording-errors/>, <https://opentelemetry.io/docs/specs/semconv/http/http-spans/#http-client-span>, <https://micronaut-projects.github.io/micronaut-tracing/latest/guide/index.html>
- Observability: <https://opentelemetry.io/docs/specs/otel/trace/api/#span>, <https://opentelemetry.io/docs/specs/semconv/http/http-spans/#name>, <https://opentelemetry.io/docs/specs/otel/trace/api/#spankind>, <https://opentelemetry.io/docs/specs/otel/trace/api/#set-status>, <https://opentelemetry.io/docs/specs/semconv/http/http-spans/#status>, <https://opentelemetry.io/docs/specs/semconv/general/recording-errors/>, <https://opentelemetry.io/docs/zero-code/java/agent/annotations/>, <https://opentelemetry.io/docs/specs/semconv/http/http-spans/#http-server-span>, <https://opentelemetry.io/docs/specs/semconv/faas/faas-spans/>, <https://learn.microsoft.com/en-us/azure/azure-functions/opentelemetry-howto#resource-detectors-and-semantic-conventions>, <https://opentelemetry.io/docs/specs/semconv/resource/service/>, <https://micronaut-projects.github.io/micronaut-tracing/latest/guide/index.html>, <https://learn.microsoft.com/en-us/azure/azure-functions/functions-host-json#applicationinsights>, <https://learn.microsoft.com/en-us/azure/azure-monitor/app/opentelemetry-configuration>, <https://learn.microsoft.com/en-us/azure/azure-monitor/app/java-standalone-config#sampling-overrides>, <https://learn.microsoft.com/en-us/azure/azure-functions/opentelemetry-howto#missing-request-telemetry>
- Not yet verified: <https://opentelemetry.io/docs/specs/semconv/messaging/azure-messaging/>, <https://opentelemetry.io/docs/specs/semconv/exceptions/exceptions-spans/>

## otel-metrics.md

- Code: <https://micronaut-projects.github.io/micronaut-micrometer/latest/guide/index.html>
- Observability: <https://opentelemetry.io/docs/specs/semconv/general/metrics/#instrument-units>, <https://opentelemetry.io/docs/specs/semconv/general/naming/>, <https://opentelemetry.io/docs/specs/otel/metrics/supplementary-guidelines/#instrument-selection>, <https://opentelemetry.io/docs/specs/semconv/http/http-metrics/#metric-httpserverrequestduration>, <https://opentelemetry.io/docs/specs/otel/metrics/sdk/#cardinality-limits>, <https://learn.microsoft.com/en-us/azure/azure-monitor/app/opentelemetry-sampling>

## otel-logs.md

- Code: <https://github.com/open-telemetry/opentelemetry-java-instrumentation/blob/main/instrumentation/logback/logback-appender-1.0/library/README.md>
- Security: <https://github.com/open-telemetry/opentelemetry-java-instrumentation/blob/main/instrumentation/logback/logback-appender-1.0/library/README.md>
- Observability: <https://github.com/open-telemetry/opentelemetry-java-instrumentation/blob/main/docs/logger-mdc-instrumentation.md>, <https://github.com/open-telemetry/opentelemetry-java-instrumentation/blob/main/instrumentation/logback/logback-appender-1.0/library/README.md>, <https://learn.microsoft.com/en-us/troubleshoot/azure/azure-monitor/app-insights/telemetry/auto-instrumentation-troubleshoot#duplicate-logs>, <https://learn.microsoft.com/en-us/azure/azure-functions/opentelemetry-howto#console-logging>

## otel-context.md

- Code: <https://opentelemetry.io/docs/languages/java/api/#context>, <https://docs.micronaut.io/4.10.x/core/>, <https://github.com/Azure/azure-sdk-for-java/blob/main/sdk/core/azure-core-tracing-opentelemetry/README.md>
- Security: <https://opentelemetry.io/docs/concepts/signals/baggage/>, <https://www.w3.org/TR/trace-context/#denial-of-service>
- Observability: <https://www.w3.org/TR/trace-context/#version-format>, <https://opentelemetry.io/docs/concepts/signals/baggage/>, <https://opentelemetry.io/docs/specs/semconv/messaging/messaging-spans/#trace-structure>, <https://learn.microsoft.com/en-us/azure/service-bus-messaging/service-bus-end-to-end-tracing>, <https://learn.microsoft.com/en-us/azure/azure-functions/opentelemetry-howto#duplicate-operationid>

## acceptance.md

- Cucumber: <https://github.com/cucumber/cucumber-jvm/tree/main/cucumber-junit-platform-engine#suites-with-different-configurations>, <https://docs.junit.org/6.0.0/release-notes/#v6.0.0-junit-platform-deprecations-and-breaking-changes>, <https://github.com/cucumber/cucumber-jvm/tree/main/cucumber-junit-platform-engine#exclusive-resources>, <https://github.com/cucumber/cucumber-jvm/tree/main/cucumber-junit-platform-engine#configuration-options>, <https://cucumber.io/docs/bdd/better-gherkin/>
- Security: <https://github.com/cucumber/cucumber-jvm/tree/main/cucumber-junit-platform-engine#configuration-options>
- Observability: <https://github.com/cucumber/cucumber-jvm/tree/main/cucumber-junit-platform-engine#running-cucumber-with-maven-surefire-or-sbt>, <https://github.com/cucumber/cucumber-jvm/tree/main/cucumber-junit-platform-engine#configuration-options>

## terraform.md

- Versions and files: <https://developer.hashicorp.com/terraform/language/style#version-pinning>, <https://developer.hashicorp.com/terraform/language/style#code-style>, <https://developer.hashicorp.com/terraform/language/style#variables>, <https://registry.terraform.io/providers/hashicorp/azurerm/latest/docs>
- Contracts with function code: <https://github.com/cursor/plugins/blob/d42aff08aa58965d2735c4ead61a9af82b89d0d0/pstack/skills/blast-radius/SKILL.md#L35>, <https://registry.terraform.io/providers/hashicorp/azurerm/latest/docs/resources/linux_function_app>
- Safe apply: <https://github.com/cursor/plugins/blob/d42aff08aa58965d2735c4ead61a9af82b89d0d0/pstack/skills/principle-make-operations-idempotent/SKILL.md#L9-L15>, <https://developer.hashicorp.com/terraform/language/meta-arguments/lifecycle#prevent_destroy>, <https://developer.hashicorp.com/terraform/language/meta-arguments/lifecycle#ignore_changes>, <https://developer.hashicorp.com/terraform/language/style#dynamic-resource-count>
- State and backend: <https://developer.hashicorp.com/terraform/language/backend/azurerm#configuration-variables>
- Function app resources: <https://learn.microsoft.com/en-us/azure/azure-functions/functions-best-practices#storage-account-configuration>
- Security: <https://developer.hashicorp.com/terraform/language/style#gitignore>, <https://developer.hashicorp.com/terraform/language/backend/azurerm#microsoft-entra-id>, <https://developer.hashicorp.com/terraform/language/style#variables>, <https://registry.terraform.io/providers/hashicorp/azurerm/latest/docs/resources/linux_function_app>, <https://github.com/addyosmani/agent-skills/blob/e997ac5b9a74eab332d5e9793bb38a38c8cfdd74/agents/security-auditor.md#L39>
- Observability: <https://registry.terraform.io/providers/hashicorp/azurerm/latest/docs/resources/linux_function_app>

## alerts-dashboards.md

- Log alert rules: <https://registry.terraform.io/providers/hashicorp/azurerm/latest/docs/resources/monitor_scheduled_query_rules_alert_v2>
- Security: <https://learn.microsoft.com/en-us/azure/azure-monitor/alerts/best-practices-alerts#security>
- Observability: <https://github.com/addyosmani/agent-skills/blob/e997ac5b9a74eab332d5e9793bb38a38c8cfdd74/skills/observability-and-instrumentation/SKILL.md#L125-L130>, <https://github.com/addyosmani/agent-skills/blob/e997ac5b9a74eab332d5e9793bb38a38c8cfdd74/skills/observability-and-instrumentation/SKILL.md#L132>, <https://github.com/addyosmani/agent-skills/blob/e997ac5b9a74eab332d5e9793bb38a38c8cfdd74/skills/observability-and-instrumentation/SKILL.md#L154-L162>, <https://github.com/addyosmani/agent-skills/blob/e997ac5b9a74eab332d5e9793bb38a38c8cfdd74/skills/observability-and-instrumentation/SKILL.md#L170>, <https://github.com/addyosmani/agent-skills/blob/e997ac5b9a74eab332d5e9793bb38a38c8cfdd74/skills/observability-and-instrumentation/SKILL.md#L168>, <https://github.com/addyosmani/agent-skills/blob/e997ac5b9a74eab332d5e9793bb38a38c8cfdd74/skills/observability-and-instrumentation/SKILL.md#L169>, <https://learn.microsoft.com/en-us/azure/azure-monitor/alerts/best-practices-alerts#reliability>, <https://learn.microsoft.com/en-us/azure/azure-monitor/alerts/best-practices-alerts#cost-optimization>, <https://registry.terraform.io/providers/hashicorp/azurerm/latest/docs/resources/monitor_scheduled_query_rules_alert_v2>, <https://learn.microsoft.com/en-us/azure/azure-monitor/alerts/alerts-create-log-alert-rule#configure-alert-rule-conditions>, <https://github.com/addyosmani/agent-skills/blob/e997ac5b9a74eab332d5e9793bb38a38c8cfdd74/skills/observability-and-instrumentation/SKILL.md#L190-L197>, <https://github.com/addyosmani/agent-skills/blob/e997ac5b9a74eab332d5e9793bb38a38c8cfdd74/skills/observability-and-instrumentation/SKILL.md#L194-L197>, <https://registry.terraform.io/providers/hashicorp/azurerm/latest/docs/resources/application_insights_workbook>
- Not yet verified: <https://learn.microsoft.com/en-us/azure/azure-monitor/app/java-standalone-config#json-configuration-source>

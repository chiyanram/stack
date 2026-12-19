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
  - "Baggage"
  - "PropagatedContext"
  - "ReactorPropagation"
  - "Context.wrap"
  - "ServiceBus"
  - "servicebus"
  - "Diagnostic-Id"
  - "PARENT_TRACE_CONTEXT_KEY"
---
# OpenTelemetry context propagation

## Code

- Wrap an executor with `Context.wrap(…)` when you hand work to another thread without the agent, because the current context is thread-local.
- In Micronaut, carry thread-locals such as the MDC across threads with `PropagatedContext`, and into Reactor with `ReactorPropagation.addPropagatedContext`, because the framework propagates only what the propagated context holds.
- Pass an explicit parent to an Azure SDK call with `PARENT_TRACE_CONTEXT_KEY` when the calling thread has no current context, because the SDK otherwise parents on whatever is current.

## Security

### Context propagation

- Put no personal data in `tracestate` or Baggage, and strip Baggage before calls to third parties, because instrumentation copies Baggage into outgoing headers.
- Do not trust a sampled flag from an unauthenticated public caller, because an attacker can force tracing overhead.

## Observability

### Context propagation

- Propagate W3C `traceparent` and `tracestate`, and keep `otel.propagators` at `tracecontext, baggage` unless a downstream needs more, because that is the interoperable format and the Micronaut default.
- Copy a Baggage entry to a span attribute explicitly when you need it in a query, because Baggage is not attached to spans, metrics or logs.
- Attach the creation context to each message you produce, and on the consumer link the process span to it; make it the parent only when one message is processed alone, because a batch has many producers and a span has one parent.
- Expect Service Bus trace context in the message application property `Diagnostic-Id` (traceparent format), set by the client library on send, because that is its defined carrier.
- Never reuse one `traceparent` across calls in a Function, because the operation id comes from it and reuse merges operations.

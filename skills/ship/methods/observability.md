# Observability

The method for instrumenting a change. The concrete rules (span names, metric units, attributes, sampling, the
telemetry path) come in the stack rules file; general practice (structured logs, log levels, RED, no personal data in
telemetry) is assumed.

## Process

### 1. Questions first

Write 2–4 questions on-call will ask about this change. Every new signal answers one of them; a signal that
answers none is noise, and a question no signal answers is a finding.

```
FEATURE: publish the order event after the order is accepted
1. What fraction of accepted orders fail to publish?
2. When a publish fails, why? (auth, timeout, message too large?)
3. Is the publish slower than usual?
```

### 2. Logs

- Structured key-values, never concatenation or a format string (in Java: the SLF4J fluent API with `addKeyValue`).
- Log inside an active span, so the line carries the trace id. A log call outside a span is an orphan.
- Allowlist fields. Never log a whole request body, message payload or header set.

### 3. Correlation

- The correlation id is the trace id. It is accepted at the boundary and must reach every message the change
  publishes, so the consumer continues the same trace.
- Carry the context across every thread hop (executors, reactive chains). The trace dies at the gap.

### 4. Name the entry point

When more than one entry point writes to one log (an HTTP endpoint, a scheduled job, a manual run), stamp the entry
point where the run starts. A correlation id names a run, not the code path that started it; without the field, a
line is attributed by elimination.

The entry point is a closed set, so it is an enum. One method serves every entry point, so the span and the log lines
carry the same field. The name is `app.entry_point`; semantic conventions reserve `source.*`.

```java
RunOutcome run(final EntryPoint entryPoint, final JobRequest request) {
    Span.current().setAttribute("app.entry_point", entryPoint.label());
    try (final var ignored = MDC.putCloseable("app.entry_point", entryPoint.label())) {
        return job.run(request);
    }
}
```

### 5. Metrics and traces

- Automatic instrumentation covers the transport (HTTP in and out, SDK calls). Add an instrument only for what it
  cannot see, such as a business step.
- Attributes come from small fixed sets (route template, status class, error type). Never an id, a URL or message
  text.
- One instrumentation path per service, the one the repo profile records. Two paths double every span.

### 6. Prove the telemetry in a test

Instrumentation is code. Test it against an in-memory telemetry SDK: assert the span or metric the on-call questions
need, by name and status, in one assertion chain.

### 7. Dashboards

- The service view shows failure rate, p99 latency, traffic and saturation, and a panel per dependency (failure rate
  and latency).
- It answers the on-call questions from step 1, not "everything except the answer".
- Causes (CPU, memory, restarts) go on the dashboard, not on a pager.
- Default time range 1h–6h. The dashboard is kept as code, not edited only in the portal.

## Red flags

- A new endpoint, publish or outbound call where an on-call question (step 1) has no signal, automatic instrumentation included
- A log call outside any span, or built by concatenation
- A published message that does not carry the trace context
- One log written by several entry points with no `app.entry_point` field
- An id, URL or error message as a metric attribute
- Two instrumentation paths in one service

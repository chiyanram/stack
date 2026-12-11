# Spec: FX rates service

## Defaults
- The repo is empty: ticket t1 is a skeleton (Gradle Kotlin DSL build, wrapper, app that starts, one passing test), made with Micronaut Launch. `from micronaut.io/launch`
- Provider HTTP client: a Micronaut declarative @Client interface. `from Micronaut docs`
- Cache: micronaut-cache-caffeine, expire-after-write 60s. `from 04-interview.md` + `from Micronaut docs`
- Telemetry: one log line per provider call failure; Micrometer timer and error counter on provider calls. `assumed`
- Versions: current stable Micronaut, Java and plugins at build time; never asked. `assumed`
- Local run: a WireMock stub of the provider for local runs, with a README section on how to start it. `assumed`
- Provider down: 2 s timeout, 1 retry, no stale rate served, 503 to the caller. `assumed` (operator: no preference)

## Tickets
- t1 skeleton. Reason: a repo with no code starts with a skeleton ticket.
- t2 rates endpoint with cache and WireMock tests, after: t1. Reason: one HTTP contract, one PR.

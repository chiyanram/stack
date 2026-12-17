# Java guardrails: contracts

An HTTP API or event change is one-way. These checks put each change in the diff and stop the ones nobody approved.

## Apply: HTTP API

1. Paste block 10 of `assets/contracts/build.gradle.kts.snippet` and replace `__SERVICE__` with the service name.
2. Add `micronaut.openapi.filename=<service>` to `openapi.properties` at the repo root, and `@OpenAPIDefinition(info = @Info(title = …, version = …))` on the application class.
3. Run `./gradlew updateOpenApiSnapshot` and commit `src/main/openapi/<service>.yml`.
4. Breaking changes: Ship's `scripts/api-diff.sh --repo <dir> --base origin/main --spec src/main/openapi/<service>.yml [--err-ignore src/main/openapi/accepted-breaks.txt]`. Exit 0 no break, 1 a break, 2 unknown.
5. A break the human approved at plan approval gets one line in `accepted-breaks.txt`: `<METHOD> <path> <oasdiff message>`, for example `GET /orders/{id} api removed without deprecation`. Never add a line to make the check pass.

## Apply: events

1. For each Service Bus event the repo publishes, copy `assets/contracts/src/test/java/EventContractTest.java.template` to the event's test package as `<Event>ContractTest.java`.
2. Replace `__PACKAGE__`, `__EVENT__`, `__EVENT_FILE__` (kebab case), `__MESSAGE_BUILDER__` and `__BUILD_METHOD__` (the bean and method that build the `ServiceBusMessage`), and `__FIXED_EVENT__` (a constructor call with fixed values: no `now()`, no random id). Add its imports.
3. Write `src/test/resources/contracts/<event>-v1.json` from today's message: `subject`, `contentType`, `applicationProperties`, `body`.
4. After an approved additive change, edit the file. A breaking change adds `<event>-v2.json` and its own test; the publisher sends both versions; v1 goes only when no consumer reads it.

## Prove it in the repo

1. Add an endpoint without updating the snapshot; `./gradlew check` fails with `OpenAPI spec changed: src/main/openapi/<service>.yml differs from the generated spec at line N`. Revert.
2. On a scratch branch, remove a response field, update the snapshot, commit, and run `api-diff.sh` against the base: exit 1 with `error [response-required-property-removed]`. Delete the branch.
3. Rename a field of the event record; `./gradlew test` fails with `field/property 'body' differ` and the missing keys. Revert.

## Gotchas

- `micronaut.openapi.filename` takes the name without extension: `orders.yml` writes `orders.yml.yml`.
- Micronaut 5 jars are Java 25 class files: set `options.release = 25`.
- `api-diff.sh` exit 2 is unknown, never clean: bad ref, missing spec or ignore file, no oasdiff and no Docker, Docker daemon down, YAML that does not parse.
- A base ref with no spec yet passes: "new API, nothing to compare".
- A new optional field or a new endpoint passes; a removed field or endpoint, a new required request field or a changed type fails.
- Micronaut's `JsonNode` has no readable `toString`: a failed compare shows only hashes. The template compares maps with `usingRecursiveComparison()`.
- Micronaut serde generates public `Serde<Type>Serializer` classes for a non-public `@Serdeable` type: base's `ArchitectureTest` skips them through `GENERATED_BY_MICRONAUT`.

## Files

- `assets/contracts/build.gradle.kts.snippet`: block 10; open at HTTP step 1.
- `assets/contracts/src/test/java/EventContractTest.java.template`: open at events step 1.

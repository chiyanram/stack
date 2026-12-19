---
paths:
  - "**/src/main/java/**/*.java"
  - "**/src/main/resources/application*.yml"
  - "**/src/main/resources/application*.properties"
  - "**/pom.xml"
  - "**/build.gradle*"
  - "**/gradle.properties"
  - "**/micronaut-cli.yml"
applyTo: "**/src/main/java/**/*.java,**/src/main/resources/application*.yml,**/src/main/resources/application*.properties,**/pom.xml,**/build.gradle*,**/gradle.properties,**/micronaut-cli.yml"
---
# Java and Micronaut

## Serialization and validation

- Annotate every type that crosses the JSON boundary with `@Serdeable` (or `@Serdeable.Serializable` / `.Deserializable`), because Micronaut Serialization refuses types that are not marked.
- Put `micronaut-serde-processor` on the annotation processor path (`annotationProcessorPaths` in Maven, `annotationProcessor` in Gradle), because serializers are generated at build time from bean introspection.
- Use `@SerdeImport` for a third-party type you cannot annotate, because a third-party type without `@Serdeable` does not serialize; only its public members are used.
- With Jackson Databind, put `@JsonProperty` on each constructor parameter of a class with no default constructor, because Micronaut 5 removed the Jackson bean introspection module.
- With `micronaut-jackson-databind`, check every Jackson config key and default the repo relies on, because Micronaut 5 moves to Jackson 3, which renames keys and changes defaults.
- Annotate request and data classes that carry constraints with `@Introspected` (or a meta-annotation that implies it), because validation reads constraints through bean introspection.
- Add `micronaut-validation-processor` to the annotation processor path and `micronaut-validation` as a dependency, because without them constraint annotations are not processed.
- Where a service returns a sealed outcome, validate its request inside the service: inject `Validator`, call `validate`, and return the violations as a case of the outcome, because `@Valid` on the controller parameter throws `ConstraintViolationException` before the method runs, so invalid input leaves through an exception handler while every other outcome leaves through the type.

## Namespaces and nullability

- Use `jakarta.validation.*` and `jakarta.inject.*`, never `javax.*`, because Micronaut 4 moved to the Jakarta namespaces.
- Use JSpecify `org.jspecify.annotations.Nullable` / `NonNull` in new code, because Micronaut 5 APIs use them and the project recommends them.

## Threads

- Annotate a controller method that blocks (a blocking client, file I/O) with `@ExecuteOn(TaskExecutors.BLOCKING)`, because thread selection is `MANUAL` and blocking on the Netty event loop stalls every request. On Java 21+ `BLOCKING` uses virtual threads.
- Check filters and request listeners that depend on their thread, because in Micronaut 5 the chosen executor also runs them; `micronaut.server.netty.redispatch-non-blocking-only` controls the second hop.
- Prefer `ScopedValue` to `ThreadLocal` for per-request context, because Scoped Values are final in Java 25 and fit virtual threads.
- Keep `StructuredTaskScope` out of production code, because Structured Concurrency is still a preview API in Java 25 and will change.

## Injection and configuration

- Use constructor injection, and never inject into `private` fields, because private field injection needs reflection.
- Bind configuration with `@ConfigurationProperties` classes, not scattered `@Value`, because the class is type-safe, bound without reflection, and can carry `jakarta.validation` annotations.
- Never ship two `application.yml` (or `application.properties`) files on the classpath, for example one inside a library jar, because Micronaut 5 fails start-up with a `ConfigurationException`.
- Use config import (for example Azure Key Vault) instead of bootstrap configuration, because bootstrap configuration is deprecated in Micronaut 5.

## HTTP

- Declare outbound HTTP calls as `@Client(id = "x")` interfaces (service id in kebab-case) and set `micronaut.http.services.x.urls` and `read-timeout` in config, because a hard-coded URL cannot change per environment; production overrides with `MICRONAUT_HTTP_SERVICES_X_URLS`.
- Map domain exceptions with an `ExceptionHandler<E, HttpResponse<T>>` bean that returns an error status, because a handler that returns a plain object gives 200 OK since Micronaut 4.

## Build and language level

- Set Java 25 and the Micronaut 5 parent or plugin versions together (Maven `jdk.version` and `release.version`; Gradle Java compatibility 25 and `micronautVersion`), because Java 25 is the Micronaut 5 baseline.
- Compile Micronaut 5 code with release 25 (Gradle `options.release = 25` or toolchain 25, Maven `maven.compiler.release` 25), because Micronaut 5 jars are Java 25 class files and Gradle refuses them on a lower release ("is only compatible with JVM runtime version 25 or newer").

## Security

### Serialization and validation

- Put `@Valid` on a bean method parameter whose object must be validated, unless the method validates it with an injected `Validator`, and put method constraints only on bean classes (`@Singleton`, `@Controller`), because constraints on non-bean classes are not enforced.

### Injection and configuration

- Put environment-specific values in `application-<env>.yml`, and secrets in environment variables or a secret store, because the active environment selects the file and a secret in a committed yml file leaks.

### HTTP

- Never depend on the `Authorization` header after a redirect to another origin, because the Micronaut 5 client drops `Authorization`, `Proxy-Authorization` and `Cookie` on a cross-origin redirect.

### Security modules

- Use `micronaut-security-processor` on the annotation processor path, not `micronaut-security-annotations`, because otherwise `@RolesAllowed`, `@PermitAll` and `@DenyAll` stop being mapped in Micronaut 5.

## Not yet verified

- `com.fasterxml.jackson.databind.*` imports in a Micronaut 5 repo suggest an unfinished Jackson 3 migration (`tools.jackson`). This rule comes from prior knowledge; fetch the Jackson 3 migration guide before you report it as CHANGES. Until then, report it as a Note.

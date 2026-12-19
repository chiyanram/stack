---
paths:
  - "**/src/test/java/**/*.java"
  - "**/src/integrationTest/**"
  - "**/docker-compose*.y*ml"
  - "**/compose*.y*ml"
  - "**/pom.xml"
  - "**/build.gradle*"
applyTo: "**/src/test/java/**/*.java,**/src/integrationTest/**,**/docker-compose*.y*ml,**/compose*.y*ml,**/pom.xml,**/build.gradle*"
ship-code-has:
  - "import org.testcontainers"
  - "@Testcontainers"
  - "@Container"
  - "ComposeContainer"
  - "GenericContainer"
  - "withExposedService"
  - "testcontainers."
---
# Testcontainers

Integration tests that start their dependencies in containers.

## Containers

- Start dependencies with an explicit Testcontainers `ComposeContainer` (Compose v2), not `DockerComposeContainer`, because Compose v1 is deprecated by Docker.
- Do not turn on Micronaut Test Resources in a module that uses `ComposeContainer`, because the build plugin then starts a second set of containers.
- Run `@Testcontainers` classes sequentially, never with JUnit parallel execution, because only sequential execution is tested.
- Declare ports with `withExposedService("svc-1", port, Wait...)` and read them with `getServiceHost` and `getServicePort`, never hard-coded host ports, because Testcontainers proxies random ports. Service names use `-`, not `_`.
- Give each compose service a wait strategy (`Wait.forHealthcheck()`, `forLogMessage`, `forListeningPort`) with `withStartupTimeout`, because the default only waits up to 60 s for the first port.
- Use `@Testcontainers` and `static @Container` fields for containers shared by a class, because instance fields restart the container for each test method.
- Use `org.testcontainers:testcontainers-junit-jupiter`, because the artifact names changed in Testcontainers 2.0.
- Never put `withReuse(true)` or `testcontainers.reuse.enable` in CI config, because reuse is experimental, not for CI, and works only from `~/.testcontainers.properties` or an environment variable.

## Not yet verified

- Pin image tags in compose files and in `new GenericContainer("img:tag")`, because a floating tag changes the test between runs. The Testcontainers docs do not state this rule (it is a team rule); report it as a Note until verified.

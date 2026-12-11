# When to Mock

Mock at **system boundaries** only:

- Another service's HTTP API
- The Azure Service Bus sender, in a unit test. An integration test uses the Service Bus emulator through
  Testcontainers.
- Time and randomness: inject a `Clock` or a `Supplier<UUID>`

Never mock our own classes, records or sealed results. In a Micronaut test, replace a boundary bean with
`@MockBean`; build everything else for real.

## Boundary interfaces: one method per operation

Each method returns one shape, so a mock needs no conditional logic. A Micronaut declarative `@Client` gives this
shape directly.

Good:

```java
interface LedgerClient {

    Optional<Account> findAccount(AccountId id);

    PostResult post(Posting posting);
}
```

Bad, the mock must branch on method and path:

```java
interface LedgerClient {

    HttpResponse<String> send(String method, String path, String body);
}
```

First classify the dependency (in-process, local stand-in, remote but ours, true external): the kind decides how the test crosses the seam. See [codebase-design-deepening.md](codebase-design-deepening.md).

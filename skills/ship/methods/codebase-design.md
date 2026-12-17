# Codebase Design

Design **deep modules**: a lot of behaviour behind a small interface, placed at a clean seam, testable through that
interface.

## Glossary

Use these terms exactly: don't substitute "component," "service," "API," or "boundary."

**Module**: anything with an interface and an implementation, at any scale: a function, class, package, or
tier-spanning slice. _Avoid_: unit, component, service.

**Interface**: everything a caller must know to use the module correctly: the type signature, but also invariants,
ordering constraints, error modes, required configuration, and performance characteristics. _Avoid_: API,
signature, the Java `interface` keyword (all too narrow).

**Implementation**: what's inside a module.

**Depth**: leverage at the interface: the behaviour a caller (or test) can exercise per unit of interface it must
learn. **Deep**: much behaviour behind a small interface. **Shallow**: the interface is nearly as complex as the
implementation. Not a ratio of lines.

**Seam** _(Michael Feathers)_: the place where a module's interface lives, where behaviour can be altered without
editing in that place. Where to put it is its own decision. _Avoid_: boundary (overloaded with DDD's bounded
context).

**Adapter**: a concrete thing that satisfies an interface at a seam. Names a role, not a size.

**Leverage**: what callers get from depth. **Locality**: what maintainers get from depth: change, bugs and
verification concentrate in one place.

## Principles

- **The deletion test.** Imagine deleting the module. If complexity vanishes, it was a pass-through. If it
  reappears across N callers, it earns its keep.
- **The interface is the test surface.** Callers and tests cross the same seam. A test that must reach past the
  interface means the module is the wrong shape.
- **One adapter is a hypothetical seam; two adapters make a real one.** Add a port only when something varies
  across it (typically production and test).
- **Internal seams stay internal.** A deep module may have seams its own tests use; don't expose them through the
  interface.

## Deepening a cluster: its dependencies

When assessing a candidate for deepening, classify its dependencies. The category determines how the deepened module is tested across its seam.

### 1. In-process

Pure computation, in-memory state, no I/O. Always deepenable: merge the modules and test through the new interface directly. No adapter needed.

### 2. Local-substitutable

Dependencies that have local test stand-ins (the Service Bus emulator in Testcontainers, an in-memory filesystem). Deepenable if the stand-in exists. The deepened module is tested with the stand-in running in the test suite. The seam is internal; no port at the module's external interface.

### 3. Remote but owned (ports and adapters)

Your own services across a network boundary (microservices, internal APIs). Define a **port** (interface) at the seam. The deep module owns the logic; the transport is injected as an **adapter**. Tests use an in-memory adapter. Production uses an HTTP or Service Bus adapter.

Recommendation shape: *"Define a port at the seam, implement an HTTP adapter for production and an in-memory adapter for testing, so the logic sits in one deep module even though it's deployed across a network."*

### 4. True external (Mock)

Third-party services you don't control. The deepened module takes the external dependency as an injected port; tests provide a mock adapter.

## Testing a deepened module: replace, don't layer

- Move each old unit test on the shallow modules to the deepened module's interface; delete one that pins only internals and name it, as [program-design.md](program-design.md) says.
- Write new tests at the deepened module's interface. The **interface is the test surface**.
- Tests assert on observable outcomes through the interface, not internal state.
- Tests should survive internal refactors, since they describe behaviour, not implementation. If a test has to change when the implementation changes, it's testing past the interface.

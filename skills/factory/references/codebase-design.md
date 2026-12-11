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

## Going deeper

- **Deepening a cluster given its dependencies**: [codebase-design-deepening.md](codebase-design-deepening.md) (dependency categories, seam discipline, how each kind is tested).
- **Exploring alternative interfaces**, see [codebase-design-twice.md](codebase-design-twice.md): spin up parallel sub-agents to design the interface several radically different ways, then compare on depth, locality, and seam placement.

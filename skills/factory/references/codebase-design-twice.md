# Design It Twice

Use it when a ticket adds a new module boundary, or the human asks ([spec-contract.md](spec-contract.md)): a parallel sub-agent pattern. Based on "Design It Twice" (Ousterhout): your first idea is unlikely to be the best.

Uses the vocabulary in [codebase-design.md](codebase-design.md): **module**, **interface**, **seam**, **adapter**, **leverage**.

## Process

### 1. Frame the problem space

Before spawning sub-agents, write down the problem space for the chosen candidate:

- The constraints any new interface would need to satisfy
- The dependencies it would rely on, and which category they fall into (see [codebase-design-deepening.md](codebase-design-deepening.md))
- A rough illustrative code sketch to ground the constraints, not a proposal, just a way to make the constraints concrete

### 2. Spawn sub-agents

Spawn 3+ sub-agents in parallel. Each must produce a **radically different** interface for the deepened module.

Prompt each sub-agent with a separate technical brief (file paths, coupling details, dependency category from [codebase-design-deepening.md](codebase-design-deepening.md), what sits behind the seam). The brief is independent of the problem space in Step 1. Give each agent a different design constraint:

- Agent 1: "Minimize the interface: aim for 1–3 entry points max. Maximise leverage per entry point."
- Agent 2: "Maximise flexibility: support many use cases and extension."
- Agent 3: "Optimise for the most common caller: make the default case trivial."
- Agent 4 (if applicable): "Design around ports & adapters for cross-seam dependencies."

Include both [codebase-design.md](codebase-design.md) vocabulary and GLOSSARY.md vocabulary in the brief so each sub-agent names things consistently with the architecture language and the project's domain language.

Each sub-agent outputs:

1. Interface (types, methods, params, plus invariants, ordering, error modes)
2. Usage example showing how callers use it
3. What the implementation hides behind the seam
4. Dependency strategy and adapters (see [codebase-design-deepening.md](codebase-design-deepening.md))
5. Trade-offs: where leverage is high, where it's thin

### 3. Compare and pick

Compare the designs by **depth** (leverage at the interface), **locality** (where change concentrates), and **seam placement**. Pick the strongest, or a hybrid when elements combine well. It becomes the design; the runner-up becomes the `Rejected shape:` line in `06-design.md`, with why. The human sees both at Go.

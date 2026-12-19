# Design It Twice

Use it when a job's design is contested ([spec-contract.md](spec-contract.md)): several designers each design one option, blind to the others. Based on "Design It Twice" (Ousterhout): your first idea is unlikely to be the best.

Uses the vocabulary in [codebase-design.md](codebase-design.md): **module**, **interface**, **seam**, **adapter**, **leverage**.

## Process

### 1. Frame the problem space

Before any designer starts, write `JOB_DIR/designs/brief.md`:

- The constraints any new interface would need to satisfy
- The dependencies it would rely on, and which category they fall into (see [codebase-design.md](codebase-design.md), Deepening a cluster)
- The technical facts from the research: file paths, coupling details, what sits behind the seam today
- The repo's domain words, from its glossary when it has one, so each option names things the way the project does
- A rough illustrative code sketch to ground the constraints, not a proposal, just a way to make the constraints concrete

### 2. Spawn the designers

Spawn three **designer** agents, in parallel when the host can, each with `JOB_DIR`, `HOME_REPO`, `REFS`, its option number `N` and one `CONSTRAINT`. Each must produce a **radically different** interface for the deepened module:

- Option 1: "Minimize the interface: aim for 1–3 entry points max. Maximise leverage per entry point."
- Option 2: "Maximise flexibility: support many use cases and extension."
- Option 3: "Optimise for the most common caller: make the default case trivial."
- Option 4, only when a dependency crosses a seam: "Design around ports & adapters for cross-seam dependencies."

Each designer writes `JOB_DIR/designs/option-N.md` and reads no other option. Spawn a designer again when it ends without its file.

### 3. Compare and pick

Read every option. Compare the designs by **depth** (leverage at the interface), **locality** (where change concentrates), and **seam placement**. Pick the strongest, or a hybrid when elements combine well. It becomes the design; the runner-up becomes the `Rejected shape:` line in `design.md`, with why. The human sees both at plan approval.

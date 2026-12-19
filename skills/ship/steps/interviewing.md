# Interview

You run it yourself, in this session, after research and before the spec: never hand it to a subagent. It settles what the code cannot answer.

Follow [grilling.md](../methods/grilling.md) and [domain-modeling.md](../methods/domain-modeling.md), with these Ship rules on top:

1. Never ask about versions and tools: follow the build file, or in a new repo the current stable release that runs here, and write it as a Default.
2. Record as you go in `interview.md`: each question and the human's answer, verbatim.
3. Ask about a default that touches an item on `REFS/one-way.md`; never settle it by silence.
4. Ask where each new secret lives (an environment variable, Key Vault, another store), unless the repo already keeps its secrets in one place: it differs per team, and a wrong guess reaches production.
5. Never ask about seams, the public boundaries the tests will use: pick them yourself. Existing seams should be preferred to new ones. Use the highest seam possible. If new seams are needed, propose them at the highest point you can. The fewer seams across the codebase, the better - the ideal number is one. An existing seam is a Default; a new seam is a Decision ([spec-contract.md](../methods/spec-contract.md), Seams).
6. Then restate the intent in a few lines under `## Intent` and ask for a plain yes, in a message of its own.
7. Decide the path yourself and write it under `## Path`, each line with its reason: a bug (the spec then has Current and Expected), a prototype detour (`REFS/prototype.md`) when only running code can answer, the ticket split, the one-way items, or "unclear: chart a map" ([mapping.md](mapping.md)). Ask only when you cannot decide, in plain words.

The interview is done when `interview.md` holds every answer, the `## Intent` with its yes, and the `## Path`.

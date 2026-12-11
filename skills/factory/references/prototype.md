# Prototype detour

When the interview finds a question that talk cannot settle (how it looks, how a state flow behaves, a timing), answer it with throwaway code before the spec. Sources: rulebook `crq/playbooks/prototype.md`; Matt Pocock `prototype` (MIT).

1. Write the question in one line, and what you must see to answer it.
2. Build two or three variants on a `prototype/<job-id>-<name>` branch in a worktree of the target repo. Keep state in memory; print the whole state after each action. No tests, no polish.
3. Show each variant. Ask what the person likes and dislikes in each. Change the one they keep until they pick it. The pick is theirs: never pick for them.
4. Write the question, the pick, why, and the branch name into `04-interview.md`. Never merge the branch. The build writes the code again from the spec.

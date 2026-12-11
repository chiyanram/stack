This method turns what the interview and research settled into a spec. Ask the human only to agree the seams (step 2); everything else comes from what you already know.

## Process

1. Explore the repo to understand the current state of the codebase, if you haven't already. Use the project's domain glossary vocabulary throughout the spec, and respect any ADRs in the area you're touching.

2. Sketch out the seams at which you're going to test the feature. Existing seams should be preferred to new ones. Use the highest seam possible. If new seams are needed, propose them at the highest point you can. The fewer seams across the codebase, the better - the ideal number is one.

Agree them with the human in one question.

3. Write the spec in the shape [spec-contract.md](spec-contract.md) defines.

Keep file paths and code snippets out of the spec, because they go stale fast; they belong in the design.

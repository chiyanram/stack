# Company standards

A company standard (a wiki page, a guideline, a policy) is kept as rules in `~/.factory/standards/<name>.md`, outside every repo. `scripts/packs.py` reads that folder with the stack packs, so the spec, the builder and each reviewer get the rules that match their files, in the rules file they already read.

`/factory standard <link>`:

1. Fetch the page in full; a Confluence page with the Atlassian MCP.
2. Write one rule for each requirement that code or infrastructure in a repo can break: what to do, then `because` and the page's reason when it gives one. Keep the page's own terms and numbers. Leave out the rest of the page.
3. Lay the file out as a stack pack ([references/stack/index.md](references/stack/index.md), How to apply a rule):

   ```
   # <page title>

   Load when: `<glob>`, `<glob>`.
   Source: <link>, read <date>

   - <rule> [lens: code|security|observability]
   ```

   `Load when:` names the files the standard governs. A rule here needs no `[source: …]` tag.
4. `<name>` is the page title as a slug. When that file exists, this is a re-read: list the rules added, removed and changed.
5. Show the human the rules. Name each one a build check could enforce: it belongs in a repo's build, where no agent can skip it, and stays here only until that check exists. Ask "Save these rules to `~/.factory/standards/<name>.md`?" and save only on a yes.
6. Run `python3 SKILL_DIR/scripts/packs.py --check`. Exit 2 names the line to fix.

# Third-party notices

Where the material in this skill comes from, at which commit, under which licence, and what changed. It moved
here from the chiyanram/skills repo with the sections below unchanged. Both sections now form one skill, verify (create and maintain). The licence texts follow.

## create-verification-skill

- Source: cursor/plugins, `pstack/skills/create-verification-skill/` (`SKILL.md` and `references/feature-map-example/`) (pstack)
- Commit: bf0c7cd80abdbf7fe47b634978a7d1b4071f71a7
- Licence: MIT, Copyright (c) 2026 Lauren Tan
- Changes: the generated skill goes in `.claude/skills/verify-<app>/`, not the Cursor folder; it names the maintenance tool
  as `/toolbox:maintain-verification-skill`. The feature-map example is copied as written.

## maintain-verification-skill

- Source: cursor/plugins, `pstack/skills/maintain-verification-skill/SKILL.md` (pstack)
- Commit: bf0c7cd80abdbf7fe47b634978a7d1b4071f71a7
- Licence: MIT, Copyright (c) 2026 Lauren Tan
- Changes: a "changed" pass ends in one commit made with the operator's yes, and the operator pushes it and opens the
  PR, where the source ships a PR itself; `.claude/skills/verify-*/` paths, not the Cursor folder.

## MIT License

Applies to every MIT section above, each with its own copyright line:

- Copyright (c) 2026 Lauren Tan

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.

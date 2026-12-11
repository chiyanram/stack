# Third-party notices

Where the material in this skill comes from, at which commit, under which licence, and what changed. It moved
here from the chiyanram/skills repo with the sections below unchanged. This copy drops the Spock, Spring Boot and Playwright stack notes. The licence texts follow.

## testing

The skill copies no file. Its rules are written here, from the sources below; some sentences keep their words.

- Source: cursor/plugins, `pstack/skills/principle-test-behavior-not-implementation/SKILL.md`,
  `pstack/skills/principle-fix-root-causes/SKILL.md`, `pstack/skills/principle-attack-the-premise/SKILL.md`,
  `pstack/skills/tdd/SKILL.md` and `pstack/skills/poteto-mode/playbooks/bug-fix.md` (pstack)
- Commit: d42aff08aa58965d2735c4ead61a9af82b89d0d0
- Licence: MIT, Copyright (c) 2026 Lauren Tan
- Changes: no file copied. It takes the two imagined edits, the legitimate-state question and the cheap always-on
  signal nearly in pstack's words; the premise written as one sentence and tested before the fix; every line traced
  to evidence; and no new test over a junk one. `diagnose.md` takes driving the surface yourself. Left out: the
  two-failed-fixes trigger, subagent delegation and the Cursor control skills.

- Source: mattpocock/skills, `skills/engineering/diagnosing-bugs/SKILL.md` (diagnosing-bugs)
- Commit: bbadaa631c37af594e5a05c9cefacd9956136b18
- Licence: MIT, Copyright (c) 2026 Matt Pocock
- Changes: no file copied. `diagnose.md` keeps its order and several of its sentences: redact with `<REDACTED>`, a
  red loop before any theory, the loop ladder in Java rungs, tighten, raise a flaky rate, the three asks when no
  loop can be built, minimise until load-bearing, 3 to 5 ranked hypotheses as predictions, one variable per probe,
  `[DEBUG-…]` tags, and done when green and the tags are gone. Left out: the HITL script, showing hypotheses to the
  user first, and the post-mortem.

- Source: obra/superpowers, `skills/test-driven-development/writing-good-tests.md` (test-driven-development)
- Commit: 22f0b463e7a5e579904dd6211a520321035526f7
- Licence: MIT, Copyright (c) 2025 Jesse Vincent
- Changes: no file copied. The skill's opening line keeps the clause "a test earns its place by". Left out: the rest.

- Source: openclaw/openclaw, `.agents/skills/test-audit/SKILL.md` and `references/audit.md` (test-audit)
- Commit: 3195fba90643c3897c538f2f6891c405331bee9c
- Licence: MIT, Copyright (c) 2026 OpenClaw Foundation
- Changes: no file copied. The skill takes the questions before a test (its contract, a bug that turns it red, why
  no test catches it already, one owning seam); the bug test kept at one seam; the junk list (no assertion, a
  self-compare, a copied enum or registry list, a source grep, an expected value from the code, a mock that
  implements what it asserts, a contract proven again at another layer); and "prove a test is junk before you
  delete it". Left out: the campaign ledger, the orphan-export check, capability flags, and source inspection kept
  when it survives a refactor.

## MIT License

Applies to every MIT section above, each with its own copyright line:

- Copyright (c) 2025 Jesse Vincent
- Copyright (c) 2026 Lauren Tan
- Copyright (c) 2026 Matt Pocock
- Copyright (c) 2026 OpenClaw Foundation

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

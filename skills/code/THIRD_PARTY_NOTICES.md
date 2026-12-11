# Third-party notices

Where the material in this skill comes from, at which commit, under which licence, and what changed. It moved
here from the chiyanram/skills repo with the sections below unchanged. This copy drops the Spring, JPA, Redis and Angular notes and the Spring filter-chain section. The licence texts follow.

## code

The skill copies no file. Its rules are written here, from the sources below; some clauses keep the sources' words.

- Source: cursor/plugins, `pstack/skills/typescript-best-practices/SKILL.md` and
  `pstack/skills/principle-type-system-discipline/SKILL.md` (pstack)
- Commit: d42aff08aa58965d2735c4ead61a9af82b89d0d0
- Licence: MIT, Copyright (c) 2026 Lauren Tan
- Changes: no file copied. The notes take variants as a union with a `kind` literal instead of optional fields, a
  branded type per id or unit made by a checking guard, a guard that checks every field its name claims, the
  non-empty tuple where a plain array forces a `!` or a cast, and types derived from a schema library or with
  `Pick`, `Omit` and `ReturnType`. Left out: the narrowing order, the even-length and range shapes, and the rest of
  its table.

- Source: mattpocock/skills, `skills/misc/migrate-to-shoehorn/SKILL.md` (migrate-to-shoehorn)
- Commit: bbadaa631c37af594e5a05c9cefacd9956136b18
- Licence: MIT, Copyright (c) 2026 Matt Pocock
- Changes: no file copied. The notes take "partial test data from a typed helper such as `fromPartial`, never
  `as`". Left out: the migration steps and `fromAny`.

- Source: cursor/plugins, `pstack/skills/blast-radius/SKILL.md`, `pstack/skills/interrogate/SKILL.md` and
  `pstack/skills/poteto-mode/playbooks/bug-fix.md` (pstack)
- Commit: d42aff08aa58965d2735c4ead61a9af82b89d0d0
- Licence: MIT, Copyright (c) 2026 Lauren Tan
- Changes: no file copied. `code-review/run.md` takes the evidence grade and "convinces whether or not it is true", and
  `verify.md` takes "a wrong surface is not a pass". Left out: the adversary fan-out and its worktrees.

- Source: mattpocock/skills, `skills/engineering/code-review/SKILL.md`, `skills/engineering/codebase-design/SKILL.md`
  and `skills/engineering/setup-matt-pocock-skills/domain.md`
- Commit: bbadaa631c37af594e5a05c9cefacd9956136b18
- Licence: MIT, Copyright (c) 2026 Matt Pocock
- Changes: no file copied. From code-review: a smell reported as "possible <smell>", a documented repo rule over the
  baseline, skip what tooling enforces, and "no honest name" as a design finding, that clause kept. From
  codebase-design: the deletion test for a pass-through. From domain.md: read the project's standards before a
  review. Left out: the two parallel sub-agents, the spec search and the smell table.

- Source: bmad-code-org/BMAD-METHOD, `skills/bmad-review/references/lens-verification-gap.md` and
  `skills/bmad-review/references/lens-edge-case-hunter.md` (bmad-review)
- Commit: 022be9314e4facd16826104a9f8033e1c5ed4fdc
- Licence: MIT, Copyright (c) 2025 BMad Code, LLC
- Changes: no file copied. `code-review/SKILL.md` takes the smallest realistic regression per changed behaviour, with its
  examples (a branch inverted, a default dropped, a field left out) and the assertion that fails on it, and the
  removed-guard check: the behaviour each removed chunk carried and where the change puts it back or retires it.
  Left out: the lens structure, the Demonstration format and the missing-adoption test.

- Source: addyosmani/agent-skills, `skills/security-and-hardening/SKILL.md` (security-and-hardening)
- Commit: 301b02b12bff98e4688e6984af6556802322bbde
- Licence: MIT, Copyright (c) 2025 Addy Osmani
- Changes: no file copied. `security.md` takes model output as untrusted input, checked against a schema before it
  reaches SQL, a shell, `innerHTML` or a path, with permissions enforced in code. Left out: the OWASP LLM numbering
  and the RAG and token-cap items.

- Source: addyosmani/agent-skills, `skills/constraint-driven-development/SKILL.md` (constraint-driven-development)
- Commit: 39b723ceebf81474d0557c1fecd01eddab585563
- Licence: MIT, Copyright (c) 2025 Addy Osmani
- Changes: no file copied. `code-review/SKILL.md` takes the floor guard from "Guard the bar itself": a script that reads the
  diff and fails the moves that lower the bar, such as a deleted or skipped test, an assertion removed from a test
  that stays, a new suppression and an empty `catch`. Left out: the CONSTRAINTS.md contract, the interview and its
  default thresholds, the ratchet and the reference script.

- Source: rrezartprebreza/spring-boot-skills, `skills/spring-boot-4/spring-security-jwt/SKILL.md`
- Commit: b90c3dbd9699c0d0bfb81660c857ef58262168e6
- Licence: MIT, Copyright (c) 2026 Rrezart Prebreza
- Changes: no file copied. `security.md` takes a new refresh token on every use with the old one revoked. Left out:
  the example code and the token-family store.

## MIT License

Applies to every MIT section above, each with its own copyright line:

- Copyright (c) 2025 Addy Osmani
- Copyright (c) 2025 BMad Code, LLC
- Copyright (c) 2026 Lauren Tan
- Copyright (c) 2026 Matt Pocock
- Copyright (c) 2026 Rrezart Prebreza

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

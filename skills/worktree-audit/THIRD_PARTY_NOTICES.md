# Third-party notices

Where the material in this skill comes from, at which commit, under which licence, and what changed. It moved
here from the chiyanram/skills repo with the sections below unchanged. The licence texts follow.

## worktree-audit

- Source: cursor/plugins, `pstack/skills/poteto-mode/scripts/worktree-audit.sh` and `playbooks/worktree-cleanup.md` (pstack)
- Commit: d42aff08aa58965d2735c4ead61a9af82b89d0d0
- Licence: MIT, Copyright (c) 2026 Lauren Tan
- Changes: the script reads Claude Code sessions in place of Cursor transcripts and drops the `origin` CLI; the skill
  keeps the playbook's buckets and read-only audit, and prints removal commands in place of running them.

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

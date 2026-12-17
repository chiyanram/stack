# Ship kit

This repo is the Ship kit. `install.sh` installs it once per user (the default) or into a project. Read `README.md` when you need the layout, `docs/how-it-works.md` when you change the loop, and `GLOSSARY.md` when a term is unclear.

## Commands

- Render the host copies: `python3 scripts/sync.py`. Check them: `python3 scripts/sync.py check`.
- Tests: `python3 -m unittest discover -s scripts -p 'test_*.py'` and `python3 -m unittest discover -s skills/ship/scripts -p 'test_*.py'`. One file: `python3 -m unittest skills/ship/scripts/test_job.py`.
- Packs: `python3 skills/ship/scripts/packs.py --check`.
- Scripts are Python 3.11+ standard library only; add no dependency.

The hooks in `.claude/settings.json` (`scripts/kit-guard.py`) and `.github/workflows/check.yml` run these and refuse edits to generated files, a commit while a check fails, and a commit message that is not a Conventional Commit with a full body. `sync.py` checks the shape of every skill, agent and rule pack; its errors name the fix.

## Edit the sources

Edit `skills/<name>/` and `workers/<name>.md`, then run `sync.py`. `.claude/`, `.agents/` and `.github/agents/` are generated.

- Agent and skill text names no host tool: no `SendMessage`, no "in one message". Files carry every hand-off.
- A change to `skills/java-guardrails/` is proven in a repo: a planted violation fails with its message, and the clean repo passes the full gate. Tag a pack rule `[enforced: tool:check]` only for a check proven there and listed in `java-guardrails/references/rule-map.md`.
- When you adapt more of another author's work, keep their licence text in `skills/ship/THIRD_PARTY_NOTICES.md`.
- A wording change to a skill or agent is a behaviour change: test it like code.

## Rules

- Add a rule, a reference section or a pack rule only when a real job showed an agent needed it: a revert, a fix-forward, a rework round or a retro finding (`JOB_DIR/retro.md`, `~/.ship/lessons.md`), not how a review comment reads. Never add what a strong agent already does. Delete what no job has needed. A pack rule moves to the rulebook only through the rulebook's pull request flow.
- To change Ship's loop, edit `skills/ship/SKILL.md` and its steps together.
- `install.sh` writes into a repo only with `--project` or a "project" answer, and then only its skill and agent files; it never touches a repo's code or job files, never commits, never overwrites a skill or agent file Ship did not write, edits `~/.claude/settings.json` only to add rules with `--add-safe-rules` or to remove the old wildcard commit rules it once wrote, and never pushes.
- `README.md` and `docs/` hold only what stays true from job to job: no job ids, ticket details, run results, counts, dates or tool versions.
- Draw a docs diagram in Excalidraw: keep its `.excalidraw` source next to the exported `.svg` in `docs/diagrams/`, and export again after each edit.

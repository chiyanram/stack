# Ship kit

This repo is the Ship kit. `install.sh` installs it once per user (the default) or into a project. Read `README.md` when you need the layout, `docs/how-it-works.md` when you change the loop, and `GLOSSARY.md` when a term is unclear.

## Commands

- Render the host copies: `python3 scripts/sync.py`. Check them: `python3 scripts/sync.py check`.
- Tests: `python3 -m unittest discover -s scripts -p 'test_*.py'` and `python3 -m unittest discover -s skills/ship/scripts -p 'test_*.py'`. One file: `python3 -m unittest skills/ship/scripts/test_job.py`.
- Packs: `python3 skills/ship/scripts/packs.py --check`.
- Scripts are Python 3.11+ standard library only; add no dependency.

The hooks in `.claude/settings.json` (`scripts/kit-guard.py`) and `.github/workflows/check.yml` run these and refuse edits to generated files, a commit while a check fails, and a commit message that is not a Conventional Commit with a full body. `sync.py` checks the shape of every skill, agent and rule pack, host tool names, links, docs facts and diagram pairs; `scripts/test_install.py` pins what `install.sh` may write. Their errors name the fix.

## Edit the sources

Edit `skills/<name>/`, `workers/<name>.md` and `path-rules/<name>.md`, then run `sync.py`. `.claude/`, `.agents/`, `.github/agents/` and `.github/instructions/` are generated.

- A change to `skills/java-guardrails/` is proven in a repo: a planted violation fails with its message, and the clean repo passes the full gate.
- When you adapt more of another author's work, keep their licence text in `skills/ship/THIRD_PARTY_NOTICES.md`.
- A wording change to a skill or agent is a behaviour change: test it like code.
- A rule that applies only to some files (a language, test sources) goes in `path-rules/`, once, not in a skill or a pack.

## Rules

- Add a rule, a reference section or a pack rule only when a real job showed an agent needed it: a revert, a fix-forward, a rework round or a retro finding (`JOB_DIR/retro.md`, `~/.ship/lessons.md`), not how a review comment reads. Never add what a strong agent already does. Delete what no job has needed. A pack rule moves to the rulebook only through the rulebook's pull request flow.
- To change Ship's loop, edit `skills/ship/SKILL.md` and its steps together.
- `README.md` and `docs/` say only what stays true from job to job: no ticket details, run results or counts.
- After you edit a diagram's `.excalidraw` source in `docs/diagrams/`, export its `.svg` again.

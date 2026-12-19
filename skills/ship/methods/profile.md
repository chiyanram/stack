# Repo profile

The lead agent writes `SHIP/repos/<repo>.md` on a repo's first job, after slice 1 of a new repo, and on `/ship profile`. Read the repo's agent docs, README, CONTRIBUTING, build files and CI config. Write only what an agent cannot find there, and "unknown" rather than a guess. Run each check command once. Keep `## Overrides (human)` byte for byte.

Write exactly these sections:

- `## Check`: one line per rung, each an exact command and whether it passed just now, or `none` when the repo has no command for it: `lint`, `changed tests` (with a placeholder for a test filter), `full gate`. Then one line: what a Given/When/Then scenario becomes in this repo (a unit test in <frame>, a `terraform plan` assertion, a query check).
- `## MUSTs`: **Ask first** and **Never**, each item with its source (`file:line`). Versions and tools are never an Ask first item.
- `## Ship`, one `key: value` per line; `scripts/packs.py` reads `stack:` and `guardrails:`:
  - `forge:` (github or gitlab, from `git remote get-url origin`, or `no remote`), `owner/name:`, `base:`, `worktree setup:` (files to copy, setup command), `profiled at:` (short SHA of the base).
  - `stack:` as `stack: java=25, micronaut=5.2.9, …` with each tool `RULES/index.md` lists, read from the build or lock files, or `unknown`; leave out tools the repo does not use. Also `telemetry` (`otel` when `host.json` has `"telemetryMode": "OpenTelemetry"`, `agent` when the app settings set `APPLICATIONINSIGHTS_ENABLE_AGENT=true`, else `host`) and `metrics-api` (`micrometer` or `otel`); leave both out when the repo has no `host.json` and its build names no telemetry library.
  - `guardrails:` the checks that run in the full gate, from this list: `spotless`, `checkstyle`, `pmd`, `archunit`, `errorprone`, `nullaway`, `testlayout`, `pitest`, `locking`, `dependency-analysis`, `openapi`, `oasdiff` (also `openapi spec:` with its path), `golden`; or `none`.
  - `start:` the command that starts the service locally with its dependencies (from the README, a compose file or the build), or `unknown`; the run lens uses it.
  - `commit convention:`, `branch pattern:` (placeholders `<key>`, `<job>`, `<ticket>`, `<slug>`; default `ship/<job>-<ticket>`), `changelog:` (a file or `none`), `tiny diff: at most 2 files, under 50 lines`.
  - `stack warnings:` each unsupported combination from `RULES/index.md` the repo has, or `none`.
  - `review guide:` `REVIEW.md` when the repo has one at its root on `base:`, else `none`. With `none`, offer `SKILL_DIR/assets/REVIEW.md` in one line; on yes, the first ticket adds it, so it lands through that ticket's PR.
- `## Overrides (human)`: kept as it was, or empty. Its values win over every other section.

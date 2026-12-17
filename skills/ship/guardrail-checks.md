# Guardrail checks

More commands for `run-checks.sh` ([ship.md](ship.md), Checks), by what the profile's `guardrails:` line names.

- `pitest`: `T=$(python3 SKILL_DIR/scripts/changed-classes.py --repo . --base BASE_REF); [ -z "$T" ] || ./gradlew pitest -PpitTargets="$T"`. It mutates only the classes the branch changed; one surviving mutant fails it, so a test that cannot fail sends the ticket back to the builder. An empty list skips it.
- `oasdiff`: `bash SKILL_DIR/scripts/api-diff.sh --repo . --base BASE_REF --spec <the profile's OpenAPI spec path> --err-ignore src/main/openapi/accepted-breaks.txt`. A breaking HTTP change is RED. A break the human accepts goes into `accepted-breaks.txt` only with the human's yes, and `gate-diff.py` flags the new line.
- The job that adopts the guardrails: `gate-diff.py` fails on its new baselines by design. Set `needs-human`, and the human approves them.

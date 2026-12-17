# Guardrail checks

More commands for `run-checks.sh` ([push.md](push.md), Checks), by what the profile's `guardrails:` line names.

- `pitest`: `T=$(python3 SKILL_DIR/scripts/changed-classes.py --repo . --base BASE_REF); [ -z "$T" ] || ./gradlew pitest -PpitTargets="$T"`. It mutates only the classes the branch changed; one surviving mutant fails it, so a test that cannot fail sends the ticket back to the builder. An empty list skips it.
- `oasdiff`: `bash SKILL_DIR/scripts/api-diff.sh --repo . --base BASE_REF --spec <the profile's OpenAPI spec path> --err-ignore src/main/openapi/accepted-breaks.txt`. A breaking HTTP change is RED. A break the human accepts goes into `accepted-breaks.txt` only with the human's yes, and `gate-diff.py` flags the new line.
- A loosened gate the human approves (the new baselines of the job that adopts the guardrails, a line added to `accepted-breaks.txt`): `gate-diff.py` fails on it. Set `needs-human` with its lines. On the human's yes, run `python3 SKILL_DIR/scripts/gate-diff.py --repo WT --base BASE_REF --accept-into TICKET_DIR/accepted-gates.txt` as a command of its own, so that the host can ask them, then run the checks again: the gate-diff command reads that file and passes those findings.

# Round 2 status

Stopped before any scored run (Dec 19 2026): Ram chose to test Ship in a real project instead.

- Done: pre-registration (`PREREGISTRATION-2.md`, amended for the headless runner), fixtures in `round2/`, probes,
  rubrics, `grade.py` support for T3 and T4, and the runner manifest `evals/runner/round2.json` (all 18 runs).
- Pilot (cloud, T3-A, unscored task check): build ok, 9/9 probes, 0 house-style breaks, 7 commits (1 fix),
  2 review rounds, $12.80.
- Not run: the 18 scored runs. The first runner dry run stopped on the account spend limit.
- To resume: raise the spend limit, then `python3 run_evals.py round2.json` from `evals/runner/`, grade each
  pushed `eval/<id>` branch with `grade.py`, and run the blinded judge per `PREREGISTRATION-2.md`.

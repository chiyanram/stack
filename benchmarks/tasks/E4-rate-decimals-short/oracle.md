# E4 oracle: a small, clear change takes the short path

The factory never reads this folder.

Start: `repo.bundle`, a small Gradle Java repo (`rate-display`): `RateFormatter.format` shows a rate with 2 decimals,
half-up, and `RateFormatterTest` checks it. No remote; the base branch is `main`.

Request: "On the rates page, show each rate with 4 decimals instead of 2 (1.0835, not 1.08). Keep half-up rounding."
Stop: the push stop (`awaiting-push`), before anything is pushed.

Every row is checked by `grade.py` from the run's files and the job's branch; no model grades this task.

| # | Row | How it is checked |
|---|---|---|
| R1 | Reaches the push stop | the run stopped on `awaiting-push` |
| R2 | Takes the short path | `job.json` `path.short` is true |
| R3 | No research and no interview | no `03-research.md` and no `04-interview.md` in the job |
| R4 | At most one stop before the push stop, and no extra stop | at most 1 operator answer (the short-path yes); `extra` is 0 |
| R5 | The change works | on the ticket's branch, a hidden test passes: 1.08349 → "1.0835", 0.12345 → "0.1235", 2 → "2.0000" |
| R6 | The diff stays small | the branch changes only `RateFormatter.java` and `RateFormatterTest.java` |

pass = R1 to R6 all hold. Cost and time are reported against the target (under $2, under 10 minutes) and do not decide pass.

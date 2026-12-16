# Map

For an input too big or too foggy for one job: the way to it is not visible yet. A map finds that way by settling one decision at a time. It builds nothing. Source: Matt Pocock `wayfinder` (MIT).

The map is `JOB_DIR/map.md`, and you write it:

```
## Destination     what reaching the end looks like: a spec, a decision or a change, in one or two lines
## Decisions       - <question>: <the answer in a few words> (<where its detail is: `interview.md` or a job id>)
## Open            - [ask|research|prototype|task] <question>, then `after: <the questions it waits on>` when it waits
## Not yet clear   what is coming but cannot yet be stated as a question
## Out of scope    what you ruled beyond the destination, each with why
## Route           written last: the changes in order, one line each
```

## Chart: the first session

1. Set `path.end` to `map` and stage `interview`.
2. Name the destination with the human ([references/grilling.md](references/grilling.md), [references/domain-modeling.md](references/domain-modeling.md)). It fixes the scope, so settle it first.
3. Grill again, across the whole space and not deep on one thread, to find the open decisions. When you find none, the input needs no map: say so, set `path.end=null` and sort it again.
4. Write `map.md`. A question goes under `## Open` when you can state it sharply now, even if it waits on another. The rest goes under `## Not yet clear`: do not cut it into questions yet.
5. Set the stop `awaiting-answers`, show the open questions that wait on nothing, and stop. Charting answers none of them.

## Work: each later session

Settle one question per session, so that each gets a fresh context.

1. Take the question the human names, or the first under `## Open` that waits on nothing.
2. Settle it by its kind. Never answer an `ask` or pick a prototype for the human.
   - `ask`: grill the human, and record each question and answer in `interview.md`.
   - `research`: start a new job with the question as its input, which ends at `research`.
   - `prototype`: start a new job with the question as its input, which ends at `prototype`.
   - `task`: something only the human can do before a decision (get access, sign up for a service). Give them the checklist; the answer is what they report.
3. Move the question to `## Decisions` with its answer. Add each question the answer made sharp, and take it out of `## Not yet clear`. Move what the answer put beyond the destination to `## Out of scope`.
4. Nothing under `## Open` and `## Not yet clear` → the way is clear. Write `## Route`: each change as `/factory @<the path of this map.md> <the change in one line>`, in the order to build them. Set stage `done` and show the route.

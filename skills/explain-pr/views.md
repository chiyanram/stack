# Views

Which picture each chapter of `explain-pr` gets. Pick the smallest view that shows the change; a chapter whose change
has nothing to draw, such as a new constant value, gets one sentence and no picture.

## Choose by what the reader compares

| the reader compares | draw |
|---|---|
| behaviour that was replaced, rerouted or removed | before and after, in the same layout with the same labels, so only the difference moves |
| behaviour that was added | the result alone; the before is only its absence |
| the order of calls | a call tree in a `diff` block |
| files or who owns what | a shallow file tree in a `diff` block |
| what a screen is made of | a component tree with the state that matters |
| parts that call each other, with a failure path | a sequence: Mermaid in `explain.md`, plain text in chat |
| a mapping, a rule or settings | a table, with an example value and the old value struck through |
| exact text: a signature, a config value, a schema field | a focused `diff` of that text |
| the states a thing moves through | a Mermaid `stateDiagram`, with the new or changed transition marked |
| logic or an algorithm | pseudocode, with the changed lines marked in a `diff` block |
| code that is mostly new | the whole block, because a `diff` of new lines hides the order |


## Keep it small

- At most six boxes or nodes, and at most eight words in each, because a picture that needs reading is not a picture.
- Never give the same fact twice, in text and in a picture.
- A table or a status list is not a picture, and boxes need arrows between them.
- Mark each part new, changed or gone, and write on each arrow what passes to the next part.
- Write a consequence that matters, such as a wait, a count or an error, next to the part that causes it.
- Number a part with its step in the chapter, such as `[2]`, so the reader can find its lines.

## Examples

A call tree, rerouted: the handler no longer charges the card; a worker does.

```diff
 placeOrder
   saveOrder
-  chargeCard                 [1]
+  enqueue(charge)            [1]
 ChargeWorker.run
+  chargeCard, 3 retries      [2]
```

A file tree, split:

```diff
 billing/
-└── charge.ts
+├── charge.ts       # builds the charge
+└── worker.ts       # sends it, with retries
```

A rule, changed:

| plan | retries | example |
|---|---|---|
| free | ~~0~~ 1 | a failed charge is tried once more |
| paid | 3 | unchanged |

The whole picture, before and after:

```text
Before:  checkout ──order──▶ handler ──card──▶ payments (request waits up to 30 s)
After:   checkout ──order──▶ handler ──job──▶ [new] queue ──job──▶ [new] worker ──card──▶ payments
```

## The page

`scripts/render.py` turns `explain.md` into `explain.html`. Write these forms, and the page draws them.

- **Code card**: a fenced block whose info string is the language, then `path:first-last` at the head. The page shows
  the file name, the line numbers and a link to those lines at the head commit. Copy the lines from the file at the
  head, never from a diff hunk. Keep a card under about 25 lines; cut the rest with a `// …` line.

  ````text
  ```java src/main/java/shop/ChargeWorker.java:41-52
  void run(Job job) {
  ```
  ````

- **The marked part**: in a Mermaid picture, add `:::now` to the node this chapter adds or changes, such as
  `W[worker]:::now`. The page draws it in the accent colour.
- **Header**: the first lines are the title, then the link and `Head: <full sha>`. The page reads "Breaking for
  callers", the numbered changes and the levels under Watch for into a card at the top.
- **Quiz**: under Check yourself, each question is a numbered item with three task-list options, the right one `[x]`,
  then a `<details>` block with the reason and its `path:line`. Give every option the same number of words, and move
  the right one between questions, so the form gives no clue.

  ```text
  1. What would happen if the worker crashed after the charge?
     - [ ] The order would be charged twice
     - [x] The job would run again once
     - [ ] The order would stay unpaid forever
     <details><summary>Why</summary>The queue redelivers an unacked job (`worker.ts:30`).</details>
  ```

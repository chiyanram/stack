---
name: explain-pr
description: "Use only when the person types /explain-pr with a PR or MR link, owner/repo#n, group/project!n or a number (then `learn` and their own instructions, both optional). Explains one pull or merge request so a reader understands it fast: why it exists, each change in behaviour with before and after, what to watch for and the new terms. Read-only."
disable-model-invocation: true
---

# Explain PR

Help a reader understand one pull or merge request fast: what changed in behaviour, why, and what to watch for after
the merge. It explains; it does not review.

Read-only: never edit, comment on, approve, merge or check out the change, and never fetch or switch branches in a
local clone, because a tool for reading must not change what it reads. The only writes are in `./prs/<name>-<n>/`,
where `<name>` is the last part of the repo path, such as `cli` for `gitlab-org/cli`.

## 1. Read the input

- The change is a link, `owner/repo#n`, `group/project!n` or a bare number. For a bare number, take the repo and the
  host from `git remote get-url origin`; ask when that gives none.
- `learn` adds step 6. Any other words are the reader's instructions, and they win over the defaults below.
- When `./prs/<name>-<n>/explain.md` exists, compare its `Head:` line with the change's head now. The same head:
  reuse it and go to step 7. A new head: say so in one line, then start again from step 2.

## 2. Gather, before writing anything

Run the commands in [references/hosts.md](references/hosts.md) for the host: the metadata and head commit, the diff, the description, the
comments, the review threads and the commits in order. Every claim is about that head commit.

- **The ticket.** Take the first Jira key in the title, branch or body, or a linked issue, and read it, because the
  reason for a change lives in its ticket, not its description. When the tracker command is missing or fails, say so
  in one line and go on.
- **The code.** Read each file whose behaviour changes in full at the head, then the callers and callees the diff
  touches, found by the search in [references/hosts.md](references/hosts.md). Read config, schema and migration changes with the code that
  reads them. A "Before:" line is about the base commit, read the same way.
- **The words.** Read the repo's `AGENTS.md` and glossary at the head, when they exist, and use their terms.
- **A big diff.** Over about 1,500 changed lines, list the files first, then read every file that changes behaviour.

## 3. Find the changes

- Group the diff by change in behaviour, not by file. A change is one thing a user, a caller or an operator can see.
  Tests, docs and pure renames go under "Other". When nothing changes in behaviour, as in a move or a refactor, say
  so in the Summary and make each move a numbered change. When one code change gives two behaviours, the second
  chapter points to the first chapter's steps.
- For each change, answer what a newcomer asks: what was there before, what calls it, what happens on failure, and
  what it costs. Find each answer in the code, the ticket, a commit or a review thread.
- Tag each reason `stated` (name where it is stated) or `inferred`, because a reader must never take your guess for
  the author's reason.
- Read the commit messages in order. An approach that changed between commits often answers "why not the simple way?".
- Copy each `path:line` from the file fetched at the head, never from a diff hunk's offsets, and check the claim there.

## 4. Write the explanation

Write plain English: one idea per sentence, at most 20 words, active voice. Define each new term on first use. Never restate the description; the reader can read it.

Use these sections in this order, and drop one with nothing in it. Keep `explain.md` within about 80 lines for a
change under 400 changed lines; shorten the chapters first, never Watch for or Terms.

1. **Summary**: the behaviour change in one or two sentences, and "Breaking for callers: yes" or "no".
2. **The whole picture**: before and after, each part marked new, changed or gone, each arrow naming what passes,
   because the picture is what the reader should see first.
3. **Why**: from the ticket, with its link; say "part 2 of 4" when the change is one of a series.
4. **What changes**: numbered, each title verb first, each with one "Before:" line and one "After:" line.
5. **How the code does it**: one chapter per numbered change, in this order:
   - *Does*: one plain line.
   - *Picture*: the last chapter's picture again, with this chapter's part added and marked, so the reader watches one
     map assemble; another view from [references/views.md](references/views.md) only when the change cannot show on that map.
   - *Why not the simple way*: the simple way and the exact reason it fails, `stated` or `inferred`. Skip it when the
     change took the simple way.
   - *Steps*: in run order, each a code card of a `path:line` range at the head (references/views.md, "The page"), then what those
     lines do and why. Put changed contracts, schemas and config before the code that uses them.
   - *Proof*: the best evidence the change works: a screenshot, then a test run, then a test at its `path:line`, or
     "no test covers it".
   - *Cost*: what now behaves differently, or must be undone later.
6. **Watch for**: what can behave differently after the merge, each marked Low, Medium or High and as a one-way door
   (a revert does not undo it, such as a migration or a sent message) or a two-way door: untested paths,
   config, flags, migrations and contracts with other repos; then "Not touched": what a reader may expect changed but
   did not. State facts about behaviour, not verdicts.
7. **Review threads**: one line each, open or resolved.
8. **Other**: tests, docs and renames, one line each.
9. **Terms**: each word a newcomer may not know, with its plain meaning.

## 5. Save and reply

- Write the whole explanation to `./prs/<name>-<n>/explain.md`, headed by the change's link and `Head: <sha>`. After
  each write to it, run `python3 <this skill>/scripts/render.py <explain.md> --open`: the reader's page, `explain.html`.
- Write `./prs/<name>-<n>/sources.md`: each source read, one per line; then `## Prepared answers`, the newcomer
  questions the explanation does not answer, each with a short answer and its `path:line`; then `## Questions`, empty.
- In chat, give the summary, the numbered changes with their door and level, and the path to `explain.html`. When you
  can publish a page, such as a Claude Artifact, publish `explain.html` and give its link. Offer `learn` if not asked.

## 6. Learn, only when asked

Add a `## Learn` section to `explain.md`:

- **Concepts**: each pattern, library or platform feature likely new to the reader: a plain explanation, how this
  change uses it, the chapter it belongs to, and a primary source for the version the build resolves.
- **Check yourself**: three to five "What would happen if …?" questions, each a quiz (references/views.md, "The page"), because
  recalling an answer teaches more than reading it.

Then write `./prs/<name>-<n>/learning.md` with four headings, holding only what was new: New concepts, Decisions worth
reusing, Repository knowledge to promote, Dead ends to avoid.

## 7. Answer follow-ups

- Answer the question asked, short: plain words first, then the `path:line` at the head. Read `## Questions` first;
  a follow-up builds on the earlier answer, so do not repeat it.
- "Why?" or "more" goes one level deeper: the caller, the platform behaviour with a primary source, or the commit that
  chose it.
- When the reader says an answer did not land, re-pitch it smaller: context first, plain words, one concrete example
  from this change.
- When the code, the ticket or a source cannot confirm something, say so; never guess.
- An answer to a "Check yourself" question gets right, partly or wrong, and why, with its `path:line`.
- When an answer shows the explanation is wrong, fix `explain.md` and say what changed.
- Append each question and a one-line answer under `## Questions` in `sources.md`, so a later session knows what was
  asked.

Done when every change has a chapter whose steps cite `path:line` at the recorded head, every reason is tagged, and
`explain.md`, `explain.html` and `sources.md` exist.

## Gotchas

- Never edit, comment on, approve, merge or check out the change; the only writes are in `./prs/<name>-<n>/`.

## Files

- [references/hosts.md](references/hosts.md): the commands per host (GitHub, GitLab, Jira); run them at step 2.
- [references/views.md](references/views.md): which view fits each change, and the page; read at step 4.
- `scripts/`: `render.py` and `page.html`, which turn `explain.md` into `explain.html` at step 5.

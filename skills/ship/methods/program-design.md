<!-- Adapted from rulebook 0.2.0 skills/planning/program-design.md, with Ship's rules in place. -->

# Program design

How a design shows the shape of the code before anyone writes it: call trees, file trees, types and signatures, the
build order and the proof of each step.

Contents: Rules · Good / Bad (Show a call change as a call tree; Show every file, test files included; Write the usage, then the types with no bodies) · Review.

## Rules

- Plan the build as **vertical slices**: each a narrow but complete path through every layer it needs (schema, API,
  UI, tests), never one step per layer, because a layer-only step hides a defect until the last layer lands. Each
  slice ends verifiable on its own (curl, UI, integration test). Do any prefactoring
  first, as its own slice. A wide mechanical refactor that no slice can land green goes expand, migrate in batches,
  contract.
- Change an internal API by moving every caller and deleting the old one in the same change, with no compatibility shim,
  when every caller moves in one slice that lands green, because a kept old path is a second way to do the task. When
  no slice lands green, go expand, migrate in batches, contract (the slices rule), and delete the old path in the
  contract step.
- Do a mechanical edit across many files with a rerunnable script or codemod. Prove it on one unit done by hand
  first, and commit it in the PR, because a reviewer can rerun a script but not a hand edit.
- Move each test of the old API to assert the same behaviour through the new one. Delete a test that pins only the
  old API's internals, and name it in the PR, so the reviewer sees each deleted test with its reason.

## Good / Bad

One domain: a library that lets a member reserve a book that is out on loan.

### Show a call change as a call tree

**Bad**
```text
Checkout now asks the reservation queue before it lends a book. The old hold check
is no longer used.
```
The reader cannot see which caller makes the new call, or what replaces the hold check.

**Good**
```diff
 checkoutRoute
   lendBook
+    ReservationQueue.nextHolder(bookId, today)
+      reservations.findOpen(bookId)
+    rejectIfHeldForOther
-    legacyHoldCheck
```
Each new call and the removed call show at the place they run.

### Show every file, test files included

**Bad**
```text
Files: reservation-queue.ts, checkout-route.ts
```
No test file, no purpose, and the deleted hold check is missing.

**Good**
```diff
 src
 └── reservation
+    ├── reservation-queue.ts      # NEW - picks the next member for a returned book
+    ├── reservation-queue.test.ts # NEW - covers queue order and expired reservations
~    ├── checkout-route.ts         # MODIFIED - asks the queue before it lends
-    └── legacy-hold-check.ts      # DELETED - replaced by the queue
```
The reviewer sees where each file lives, why it changes, and which test grades it.

### Write the usage, then the types with no bodies

**Bad**
```text
Add a reservation type with the book, the member and an expiry date.
The queue finds the next holder when a book comes back.
```
The prose leaves open what the queue returns when nobody waits. The build settles it ad hoc.

**Good**
```ts
const next = reservationQueue.nextHolder(bookId, today);

interface Reservation {
  bookId: BookId;
  memberId: MemberId;
  expiresOn: LocalDate;
}

type NextHolder =
  | { kind: 'member'; reservation: Reservation }
  | { kind: 'nobody' };

interface ReservationQueue {
  nextHolder(bookId: BookId, today: LocalDate): NextHolder;
}
```
The usage comes first. The return type names the "nobody waits" case before any code exists.

## Review

Walk the whole design and every slice in it.

Each line is a finding, a blocker unless marked (warning).

- A call change told only in prose, with no `diff` call tree.
- A file the change touches missing from the file tree, a behaviour change with no test file, or a file with no
  purpose.
- A new type, interface or public signature the design does not show.
- A step that builds one layer alone (a table, a service, an endpoint or a screen), outside an expand-contract
  refactor.
- An internal API change that keeps the old path or a compatibility shim, outside an expand-contract refactor.

# One-way changes

A **one-way** change is one that a revert does not undo. The design marks each one, the human answers it at plan approval, and the build does it last and alone.

## The list

A slice is one-way when it does any of these:

- changes stored data or its schema (a migration, a backfill, a new required field)
- deletes data
- changes a public contract: an HTTP API, a message or event schema, a queue or topic name another system uses
- adds a runtime dependency that ships with the service (a package on the runtime classpath, a service or a cloud resource another team owns); a test or build tool is two-way
- changes CI configuration (`.github/workflows/**`, `.gitlab-ci.yml` and the files it includes)
- in Terraform: destroys or replaces a resource, moves state (`moved`, `terraform state mv`), or renames a resource address
- deletes or renames an alert, a dashboard or a saved query

The repo profile's `## MUSTs` → **Ask first** list adds to this list for that repo.

Before a breaking contract change, look for the additive route: add the new field or endpoint as optional, move the callers, then remove the old one in a later ticket. Each step is two-way; only the removal is on this list.

## In the design

Mark the slice: `ONE-WAY: <what> — <why it cannot be undone> (spec-N)`, naming its Decision `spec-N` in the spec, which has a recommendation. `spec-lint.py` refuses a mark with no Decision. The slice comes last, alone.

## In the build

A change on the list that the design does not mark is a surprise. Commit the slices that are done, stop, and raise a Decision `build-N` that names the item.

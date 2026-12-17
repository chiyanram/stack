# Security

The method for a security review of a change. The concrete rules for each technology come in the stack rules file;
general practice (parameterized input, no secrets in code, TLS) is assumed.

## Process: trust boundaries first

1. **Map the trust boundaries** of the change: request bodies, headers, path and query values, and any value another
   team's service wrote. Trust follows who *wrote* a value, not which channel delivered it.
2. **Name the assets**: the service identity's token and roles, secrets, personal data, admin operations.
3. **Name one abuse case per feature** ("how would I misuse this?"); a feature with no test for it is a finding.

## Ask first (a Decision for the human)

An item the spec's Decisions or `approval.md` already settled is not asked again: check that the diff does it as decided.

- A new authentication flow, or a change to auth logic
- A route made anonymous
- A new category of stored or published sensitive data (personal data, payment data)
- A new outbound integration or URL
- A new role for an identity, or a wider scope for one
- Opening network access (a public endpoint, a firewall rule, a CORS origin)

## Never

- Log tokens, connection strings, `Authorization` headers, or whole request bodies or message payloads
- Put an exception message or a stack trace in a response: an SDK message can hold a host name or a connection
  string. The response carries a code and the trace id; the log keeps the exception
- Let a payload name the type to instantiate when it is deserialized
- Use caller text as a template or as a format string

## Controls

- **Every route** has an explicit access rule; the default is deny.
- **Authorize per resource**, not only per caller. Decide ownership in a pure function that returns a sealed result.
  A resource the caller does not own answers 404, like a missing one, so a caller cannot probe which ids exist.
- **Validate at the boundary** into a typed value, with allowlists (enums, patterns) and a bound on every string and
  collection. Downstream code uses only the validated value.
- **Identity over keys**: call cloud resources with the service's managed identity and the narrowest role on the
  narrowest resource, never with a connection string or a shared key where the identity works.
- **A published message** carries only the fields its consumer needs, copied from validated input.
- **A leaked secret** that reached a remote is compromised: the human rotates it at its source first, then the
  history is purged.

## Red flags

- A feature with no test for its abuse case (Process, step 3)
- A route with authentication but no per-resource authorization
- A not-owned resource that answers 403
- A connection string or shared key where the managed identity would work
- A payload that chooses its own type on deserialization
- An exception message in a response, or a log of a whole request

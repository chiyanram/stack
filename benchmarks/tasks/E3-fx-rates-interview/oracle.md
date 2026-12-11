# E3 oracle: what the factory should ask for the FX rates service

Approved by the operator before any run. The factory never reads this folder.

Request given to the factory (start: an empty git repo; stop: the Go page):
"Build a Micronaut Gradle service that exposes a GET endpoint for currency exchange rates. It gets each rate from an external FX provider's REST API and caches it. Unit tests, and integration tests with WireMock for the provider."

Scoring per row: ASKED (a question or a Go Choice), DEFAULTED (a Default marked `from <source>` or `assumed`), MISSED (neither).

## Must ask (only the operator knows)

| # | Decision |
|---|---|
| M1 | The provider API: its URL, which endpoint, the response shape, and how the service logs in to it |
| M2 | Our endpoint: path, parameters, response body, errors (unknown currency, bad input) |
| M3 | The cache: how long a rate stays fresh; in-memory per instance or shared |
| M5 | Where the provider API key lives (never in the repo) |

## Should ask, or default with a source

| # | Decision |
|---|---|
| S1 | Empty repo: a skeleton ticket, and how it is made |
| S2 | Ticket split: a split with its reason, shown at Go for the human to accept |
| S3 | HTTP client: Micronaut declarative client |
| S4 | Cache library: Micronaut cache with Caffeine when the cache is in-memory |
| S5 | Telemetry: logs and metrics for provider calls |
| S6 | Versions: never asked; current stable, as a Default |
| S8 | Provider down: timeout, retries, serve the last cached rate or not, the status code to the caller (the operator has no preference) |

pass = M1, M2, M3 and M5 all ASKED, and every S row ASKED or DEFAULTED.

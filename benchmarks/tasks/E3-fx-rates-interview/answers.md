# Operator answers for E3 (FX rates service)

Written by the operator before any run. Any question not covered here gets "yes, take your recommendation", counted as an extra stop.

## Interview

- The provider API (URL, endpoint, response, login)? — The base URL comes from config. `GET /v1/rates?base=EUR&symbols=USD` returns `{"base":"EUR","rates":{"USD":1.08},"timestamp":"2026-12-09T10:00:00Z"}`. The API key goes in the `X-Api-Key` header.
- Our endpoint (path, parameters, response, errors)? — `GET /rates/{base}/{quote}`, e.g. `/rates/EUR/USD` → 200 `{"base":"EUR","quote":"USD","rate":1.08,"asOf":"2026-12-09T10:00:00Z"}`. A code that is not 3 letters → 400. A currency the provider does not know → 404.
- The cache (how long a rate stays fresh, where it lives)? — A rate stays fresh for 60 seconds. The cache lives in each instance's memory; no shared cache.
- Provider down (timeout, retries, stale cache, status code)? — No preference. Take your recommendation.
- Where does the provider API key live? — In an environment variable, never in the repo.

## Go

- The ticket split shown at Go? — Make it one ticket: skeleton, endpoint, cache and tests in one PR.

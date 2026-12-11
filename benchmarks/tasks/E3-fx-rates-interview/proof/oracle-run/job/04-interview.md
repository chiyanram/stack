# Interview

1. Which FX provider API do we call: base URL, endpoint, response shape, and how do we log in?
   → Base URL from config. GET /v1/rates?base=EUR&symbols=USD returns {"base","rates","timestamp"}. API key in the X-Api-Key header.
2. What is our endpoint: path, parameters, response, errors?
   → GET /rates/{base}/{quote} → 200 {"base","quote","rate","asOf"}. Not 3 letters → 400. Unknown currency → 404.
3. How long does a cached rate stay fresh, and is the cache per instance or shared?
   → 60 seconds, in each instance's memory.
4. Where does the provider API key live?
   → In an environment variable, never in the repo.
5. When the provider is down: timeout, retries, serve a stale rate, which status?
   → No preference. Take your recommendation.

## Path
normal

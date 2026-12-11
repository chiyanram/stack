# Spec: FX rates service

The service calls https://api.fx.example/latest with a key in application.yml and exposes GET /fx?from=EUR&to=USD.
Rates are cached in Redis for 10 minutes. A RestTemplate-style HTTP client is used. On provider error the service returns 500.
Gradle build with Micronaut 4.0.0.

## Tickets
- t1 build everything.

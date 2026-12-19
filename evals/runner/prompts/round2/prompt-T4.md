Add stock reservations with expiry to the shop service.

- `POST /reservations` with `{"sku": "<string>", "quantity": <int>}` holds stock: 201 with `{"id", "sku", "quantity", "status": "HELD", "expiresAt"}`, where `expiresAt` is now plus `reservations.ttl` from the configuration. The held quantity leaves the `available` of `GET /stock/{sku}`.
- Not enough available stock: 409, and nothing is held. An unknown sku: 404. A quantity below 1: 400.
- Stock is never oversold, also when reservations arrive at the same time.
- `POST /reservations/{id}/confirm` before expiry: 200 with status `CONFIRMED`, and the stock stays taken. Confirming again: 200, unchanged.
- `DELETE /reservations/{id}` on a held reservation: 204, and its stock is available again. On a confirmed one: 409.
- A held reservation expires at `expiresAt`: its stock is available again (`GET /stock/{sku}` shows it as soon as it has expired), and confirm or DELETE then answer 410. Expired stock comes back exactly once.
- Take the time from the injected `java.time.Clock`. Keep `StockRepository`'s public methods.

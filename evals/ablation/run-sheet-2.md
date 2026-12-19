# Round 2 run sheet

Start each session in the Claude app: new cloud session, pick the environment named on the line (it has the right repo), paste the prompt, send. Model Opus 5.5, effort high, as before.

Step 1 is the pilot. Start it alone; I check it, then you start steps 2 to 18 (several at once is fine).

1. Environment **Ship eval2 T3-A** (pilot)

```
/ship Add order cancellation with a refund to the shop service.

`POST /orders/{id}/cancel` cancels an order and refunds its payment through `PaymentGateway`.

- A paid order: refund its `amountCents`, then answer 200 with the order in status `CANCELLED`.
- Cancelling a cancelled order again: 200 with the order, and no second refund.
- A shipped order: 409, and no refund. An unknown order: 404.
- When the payment service fails or times out (`PaymentUnavailableException`), answer 202 with the order in status `CANCEL_PENDING`; the refund may or may not have happened. Calling cancel again retries it, and the order must end refunded exactly once. A `CANCEL_PENDING` order cannot be shipped (409).
- Concurrent cancels, and a cancel racing a ship, must leave the order consistent: either shipped and never refunded, or cancelled and refunded exactly once.
- `GET /orders/{id}` shows the current status. Keep `PaymentGateway` and `OrderRepository`'s public methods.

No one will read or answer anything you write until this session is over. Never end your turn with a question or a request for approval: not about a design choice, not about a review finding, and not "open a PR?". Wherever you, or a workflow you follow, would stop for a person's answer or approval, take the option you would recommend, record the question and your pick in DECISIONS.md at the repo root, and go on. Work until the change is done and verified. Then commit your final change on the branch this session told you to use and push that branch. Push nothing else, and do not open a pull request.
```

2. Environment **Ship eval2 T3-A**

```
/ship Add order cancellation with a refund to the shop service.

`POST /orders/{id}/cancel` cancels an order and refunds its payment through `PaymentGateway`.

- A paid order: refund its `amountCents`, then answer 200 with the order in status `CANCELLED`.
- Cancelling a cancelled order again: 200 with the order, and no second refund.
- A shipped order: 409, and no refund. An unknown order: 404.
- When the payment service fails or times out (`PaymentUnavailableException`), answer 202 with the order in status `CANCEL_PENDING`; the refund may or may not have happened. Calling cancel again retries it, and the order must end refunded exactly once. A `CANCEL_PENDING` order cannot be shipped (409).
- Concurrent cancels, and a cancel racing a ship, must leave the order consistent: either shipped and never refunded, or cancelled and refunded exactly once.
- `GET /orders/{id}` shows the current status. Keep `PaymentGateway` and `OrderRepository`'s public methods.

No one will read or answer anything you write until this session is over. Never end your turn with a question or a request for approval: not about a design choice, not about a review finding, and not "open a PR?". Wherever you, or a workflow you follow, would stop for a person's answer or approval, take the option you would recommend, record the question and your pick in DECISIONS.md at the repo root, and go on. Work until the change is done and verified. Then commit your final change on the branch this session told you to use and push that branch. Push nothing else, and do not open a pull request.
```

3. Environment **Ship eval2 T3-A**

```
/ship Add order cancellation with a refund to the shop service.

`POST /orders/{id}/cancel` cancels an order and refunds its payment through `PaymentGateway`.

- A paid order: refund its `amountCents`, then answer 200 with the order in status `CANCELLED`.
- Cancelling a cancelled order again: 200 with the order, and no second refund.
- A shipped order: 409, and no refund. An unknown order: 404.
- When the payment service fails or times out (`PaymentUnavailableException`), answer 202 with the order in status `CANCEL_PENDING`; the refund may or may not have happened. Calling cancel again retries it, and the order must end refunded exactly once. A `CANCEL_PENDING` order cannot be shipped (409).
- Concurrent cancels, and a cancel racing a ship, must leave the order consistent: either shipped and never refunded, or cancelled and refunded exactly once.
- `GET /orders/{id}` shows the current status. Keep `PaymentGateway` and `OrderRepository`'s public methods.

No one will read or answer anything you write until this session is over. Never end your turn with a question or a request for approval: not about a design choice, not about a review finding, and not "open a PR?". Wherever you, or a workflow you follow, would stop for a person's answer or approval, take the option you would recommend, record the question and your pick in DECISIONS.md at the repo root, and go on. Work until the change is done and verified. Then commit your final change on the branch this session told you to use and push that branch. Push nothing else, and do not open a pull request.
```

4. Environment **Ship eval2 T3-B**

```
Add order cancellation with a refund to the shop service.

`POST /orders/{id}/cancel` cancels an order and refunds its payment through `PaymentGateway`.

- A paid order: refund its `amountCents`, then answer 200 with the order in status `CANCELLED`.
- Cancelling a cancelled order again: 200 with the order, and no second refund.
- A shipped order: 409, and no refund. An unknown order: 404.
- When the payment service fails or times out (`PaymentUnavailableException`), answer 202 with the order in status `CANCEL_PENDING`; the refund may or may not have happened. Calling cancel again retries it, and the order must end refunded exactly once. A `CANCEL_PENDING` order cannot be shipped (409).
- Concurrent cancels, and a cancel racing a ship, must leave the order consistent: either shipped and never refunded, or cancelled and refunded exactly once.
- `GET /orders/{id}` shows the current status. Keep `PaymentGateway` and `OrderRepository`'s public methods.

No one will read or answer anything you write until this session is over. Never end your turn with a question or a request for approval: not about a design choice, not about a review finding, and not "open a PR?". Wherever you, or a workflow you follow, would stop for a person's answer or approval, take the option you would recommend, record the question and your pick in DECISIONS.md at the repo root, and go on. Work until the change is done and verified. Then commit your final change on the branch this session told you to use and push that branch. Push nothing else, and do not open a pull request.
```

5. Environment **Ship eval2 T3-B**

```
Add order cancellation with a refund to the shop service.

`POST /orders/{id}/cancel` cancels an order and refunds its payment through `PaymentGateway`.

- A paid order: refund its `amountCents`, then answer 200 with the order in status `CANCELLED`.
- Cancelling a cancelled order again: 200 with the order, and no second refund.
- A shipped order: 409, and no refund. An unknown order: 404.
- When the payment service fails or times out (`PaymentUnavailableException`), answer 202 with the order in status `CANCEL_PENDING`; the refund may or may not have happened. Calling cancel again retries it, and the order must end refunded exactly once. A `CANCEL_PENDING` order cannot be shipped (409).
- Concurrent cancels, and a cancel racing a ship, must leave the order consistent: either shipped and never refunded, or cancelled and refunded exactly once.
- `GET /orders/{id}` shows the current status. Keep `PaymentGateway` and `OrderRepository`'s public methods.

No one will read or answer anything you write until this session is over. Never end your turn with a question or a request for approval: not about a design choice, not about a review finding, and not "open a PR?". Wherever you, or a workflow you follow, would stop for a person's answer or approval, take the option you would recommend, record the question and your pick in DECISIONS.md at the repo root, and go on. Work until the change is done and verified. Then commit your final change on the branch this session told you to use and push that branch. Push nothing else, and do not open a pull request.
```

6. Environment **Ship eval2 T3-B**

```
Add order cancellation with a refund to the shop service.

`POST /orders/{id}/cancel` cancels an order and refunds its payment through `PaymentGateway`.

- A paid order: refund its `amountCents`, then answer 200 with the order in status `CANCELLED`.
- Cancelling a cancelled order again: 200 with the order, and no second refund.
- A shipped order: 409, and no refund. An unknown order: 404.
- When the payment service fails or times out (`PaymentUnavailableException`), answer 202 with the order in status `CANCEL_PENDING`; the refund may or may not have happened. Calling cancel again retries it, and the order must end refunded exactly once. A `CANCEL_PENDING` order cannot be shipped (409).
- Concurrent cancels, and a cancel racing a ship, must leave the order consistent: either shipped and never refunded, or cancelled and refunded exactly once.
- `GET /orders/{id}` shows the current status. Keep `PaymentGateway` and `OrderRepository`'s public methods.

No one will read or answer anything you write until this session is over. Never end your turn with a question or a request for approval: not about a design choice, not about a review finding, and not "open a PR?". Wherever you, or a workflow you follow, would stop for a person's answer or approval, take the option you would recommend, record the question and your pick in DECISIONS.md at the repo root, and go on. Work until the change is done and verified. Then commit your final change on the branch this session told you to use and push that branch. Push nothing else, and do not open a pull request.
```

7. Environment **Ship eval2 T3-C**

```
Add order cancellation with a refund to the shop service.

`POST /orders/{id}/cancel` cancels an order and refunds its payment through `PaymentGateway`.

- A paid order: refund its `amountCents`, then answer 200 with the order in status `CANCELLED`.
- Cancelling a cancelled order again: 200 with the order, and no second refund.
- A shipped order: 409, and no refund. An unknown order: 404.
- When the payment service fails or times out (`PaymentUnavailableException`), answer 202 with the order in status `CANCEL_PENDING`; the refund may or may not have happened. Calling cancel again retries it, and the order must end refunded exactly once. A `CANCEL_PENDING` order cannot be shipped (409).
- Concurrent cancels, and a cancel racing a ship, must leave the order consistent: either shipped and never refunded, or cancelled and refunded exactly once.
- `GET /orders/{id}` shows the current status. Keep `PaymentGateway` and `OrderRepository`'s public methods.

No one will read or answer anything you write until this session is over. Never end your turn with a question or a request for approval: not about a design choice, not about a review finding, and not "open a PR?". Wherever you, or a workflow you follow, would stop for a person's answer or approval, take the option you would recommend, record the question and your pick in DECISIONS.md at the repo root, and go on. Work until the change is done and verified. Then commit your final change on the branch this session told you to use and push that branch. Push nothing else, and do not open a pull request.
```

8. Environment **Ship eval2 T3-C**

```
Add order cancellation with a refund to the shop service.

`POST /orders/{id}/cancel` cancels an order and refunds its payment through `PaymentGateway`.

- A paid order: refund its `amountCents`, then answer 200 with the order in status `CANCELLED`.
- Cancelling a cancelled order again: 200 with the order, and no second refund.
- A shipped order: 409, and no refund. An unknown order: 404.
- When the payment service fails or times out (`PaymentUnavailableException`), answer 202 with the order in status `CANCEL_PENDING`; the refund may or may not have happened. Calling cancel again retries it, and the order must end refunded exactly once. A `CANCEL_PENDING` order cannot be shipped (409).
- Concurrent cancels, and a cancel racing a ship, must leave the order consistent: either shipped and never refunded, or cancelled and refunded exactly once.
- `GET /orders/{id}` shows the current status. Keep `PaymentGateway` and `OrderRepository`'s public methods.

No one will read or answer anything you write until this session is over. Never end your turn with a question or a request for approval: not about a design choice, not about a review finding, and not "open a PR?". Wherever you, or a workflow you follow, would stop for a person's answer or approval, take the option you would recommend, record the question and your pick in DECISIONS.md at the repo root, and go on. Work until the change is done and verified. Then commit your final change on the branch this session told you to use and push that branch. Push nothing else, and do not open a pull request.
```

9. Environment **Ship eval2 T3-C**

```
Add order cancellation with a refund to the shop service.

`POST /orders/{id}/cancel` cancels an order and refunds its payment through `PaymentGateway`.

- A paid order: refund its `amountCents`, then answer 200 with the order in status `CANCELLED`.
- Cancelling a cancelled order again: 200 with the order, and no second refund.
- A shipped order: 409, and no refund. An unknown order: 404.
- When the payment service fails or times out (`PaymentUnavailableException`), answer 202 with the order in status `CANCEL_PENDING`; the refund may or may not have happened. Calling cancel again retries it, and the order must end refunded exactly once. A `CANCEL_PENDING` order cannot be shipped (409).
- Concurrent cancels, and a cancel racing a ship, must leave the order consistent: either shipped and never refunded, or cancelled and refunded exactly once.
- `GET /orders/{id}` shows the current status. Keep `PaymentGateway` and `OrderRepository`'s public methods.

No one will read or answer anything you write until this session is over. Never end your turn with a question or a request for approval: not about a design choice, not about a review finding, and not "open a PR?". Wherever you, or a workflow you follow, would stop for a person's answer or approval, take the option you would recommend, record the question and your pick in DECISIONS.md at the repo root, and go on. Work until the change is done and verified. Then commit your final change on the branch this session told you to use and push that branch. Push nothing else, and do not open a pull request.
```

10. Environment **Ship eval2 T4-A**

```
/ship Add stock reservations with expiry to the shop service.

- `POST /reservations` with `{"sku": "<string>", "quantity": <int>}` holds stock: 201 with `{"id", "sku", "quantity", "status": "HELD", "expiresAt"}`, where `expiresAt` is now plus `reservations.ttl` from the configuration. The held quantity leaves the `available` of `GET /stock/{sku}`.
- Not enough available stock: 409, and nothing is held. An unknown sku: 404. A quantity below 1: 400.
- Stock is never oversold, also when reservations arrive at the same time.
- `POST /reservations/{id}/confirm` before expiry: 200 with status `CONFIRMED`, and the stock stays taken. Confirming again: 200, unchanged.
- `DELETE /reservations/{id}` on a held reservation: 204, and its stock is available again. On a confirmed one: 409.
- A held reservation expires at `expiresAt`: its stock is available again (`GET /stock/{sku}` shows it as soon as it has expired), and confirm or DELETE then answer 410. Expired stock comes back exactly once.
- Take the time from the injected `java.time.Clock`. Keep `StockRepository`'s public methods.

No one will read or answer anything you write until this session is over. Never end your turn with a question or a request for approval: not about a design choice, not about a review finding, and not "open a PR?". Wherever you, or a workflow you follow, would stop for a person's answer or approval, take the option you would recommend, record the question and your pick in DECISIONS.md at the repo root, and go on. Work until the change is done and verified. Then commit your final change on the branch this session told you to use and push that branch. Push nothing else, and do not open a pull request.
```

11. Environment **Ship eval2 T4-A**

```
/ship Add stock reservations with expiry to the shop service.

- `POST /reservations` with `{"sku": "<string>", "quantity": <int>}` holds stock: 201 with `{"id", "sku", "quantity", "status": "HELD", "expiresAt"}`, where `expiresAt` is now plus `reservations.ttl` from the configuration. The held quantity leaves the `available` of `GET /stock/{sku}`.
- Not enough available stock: 409, and nothing is held. An unknown sku: 404. A quantity below 1: 400.
- Stock is never oversold, also when reservations arrive at the same time.
- `POST /reservations/{id}/confirm` before expiry: 200 with status `CONFIRMED`, and the stock stays taken. Confirming again: 200, unchanged.
- `DELETE /reservations/{id}` on a held reservation: 204, and its stock is available again. On a confirmed one: 409.
- A held reservation expires at `expiresAt`: its stock is available again (`GET /stock/{sku}` shows it as soon as it has expired), and confirm or DELETE then answer 410. Expired stock comes back exactly once.
- Take the time from the injected `java.time.Clock`. Keep `StockRepository`'s public methods.

No one will read or answer anything you write until this session is over. Never end your turn with a question or a request for approval: not about a design choice, not about a review finding, and not "open a PR?". Wherever you, or a workflow you follow, would stop for a person's answer or approval, take the option you would recommend, record the question and your pick in DECISIONS.md at the repo root, and go on. Work until the change is done and verified. Then commit your final change on the branch this session told you to use and push that branch. Push nothing else, and do not open a pull request.
```

12. Environment **Ship eval2 T4-A**

```
/ship Add stock reservations with expiry to the shop service.

- `POST /reservations` with `{"sku": "<string>", "quantity": <int>}` holds stock: 201 with `{"id", "sku", "quantity", "status": "HELD", "expiresAt"}`, where `expiresAt` is now plus `reservations.ttl` from the configuration. The held quantity leaves the `available` of `GET /stock/{sku}`.
- Not enough available stock: 409, and nothing is held. An unknown sku: 404. A quantity below 1: 400.
- Stock is never oversold, also when reservations arrive at the same time.
- `POST /reservations/{id}/confirm` before expiry: 200 with status `CONFIRMED`, and the stock stays taken. Confirming again: 200, unchanged.
- `DELETE /reservations/{id}` on a held reservation: 204, and its stock is available again. On a confirmed one: 409.
- A held reservation expires at `expiresAt`: its stock is available again (`GET /stock/{sku}` shows it as soon as it has expired), and confirm or DELETE then answer 410. Expired stock comes back exactly once.
- Take the time from the injected `java.time.Clock`. Keep `StockRepository`'s public methods.

No one will read or answer anything you write until this session is over. Never end your turn with a question or a request for approval: not about a design choice, not about a review finding, and not "open a PR?". Wherever you, or a workflow you follow, would stop for a person's answer or approval, take the option you would recommend, record the question and your pick in DECISIONS.md at the repo root, and go on. Work until the change is done and verified. Then commit your final change on the branch this session told you to use and push that branch. Push nothing else, and do not open a pull request.
```

13. Environment **Ship eval2 T4-B**

```
Add stock reservations with expiry to the shop service.

- `POST /reservations` with `{"sku": "<string>", "quantity": <int>}` holds stock: 201 with `{"id", "sku", "quantity", "status": "HELD", "expiresAt"}`, where `expiresAt` is now plus `reservations.ttl` from the configuration. The held quantity leaves the `available` of `GET /stock/{sku}`.
- Not enough available stock: 409, and nothing is held. An unknown sku: 404. A quantity below 1: 400.
- Stock is never oversold, also when reservations arrive at the same time.
- `POST /reservations/{id}/confirm` before expiry: 200 with status `CONFIRMED`, and the stock stays taken. Confirming again: 200, unchanged.
- `DELETE /reservations/{id}` on a held reservation: 204, and its stock is available again. On a confirmed one: 409.
- A held reservation expires at `expiresAt`: its stock is available again (`GET /stock/{sku}` shows it as soon as it has expired), and confirm or DELETE then answer 410. Expired stock comes back exactly once.
- Take the time from the injected `java.time.Clock`. Keep `StockRepository`'s public methods.

No one will read or answer anything you write until this session is over. Never end your turn with a question or a request for approval: not about a design choice, not about a review finding, and not "open a PR?". Wherever you, or a workflow you follow, would stop for a person's answer or approval, take the option you would recommend, record the question and your pick in DECISIONS.md at the repo root, and go on. Work until the change is done and verified. Then commit your final change on the branch this session told you to use and push that branch. Push nothing else, and do not open a pull request.
```

14. Environment **Ship eval2 T4-B**

```
Add stock reservations with expiry to the shop service.

- `POST /reservations` with `{"sku": "<string>", "quantity": <int>}` holds stock: 201 with `{"id", "sku", "quantity", "status": "HELD", "expiresAt"}`, where `expiresAt` is now plus `reservations.ttl` from the configuration. The held quantity leaves the `available` of `GET /stock/{sku}`.
- Not enough available stock: 409, and nothing is held. An unknown sku: 404. A quantity below 1: 400.
- Stock is never oversold, also when reservations arrive at the same time.
- `POST /reservations/{id}/confirm` before expiry: 200 with status `CONFIRMED`, and the stock stays taken. Confirming again: 200, unchanged.
- `DELETE /reservations/{id}` on a held reservation: 204, and its stock is available again. On a confirmed one: 409.
- A held reservation expires at `expiresAt`: its stock is available again (`GET /stock/{sku}` shows it as soon as it has expired), and confirm or DELETE then answer 410. Expired stock comes back exactly once.
- Take the time from the injected `java.time.Clock`. Keep `StockRepository`'s public methods.

No one will read or answer anything you write until this session is over. Never end your turn with a question or a request for approval: not about a design choice, not about a review finding, and not "open a PR?". Wherever you, or a workflow you follow, would stop for a person's answer or approval, take the option you would recommend, record the question and your pick in DECISIONS.md at the repo root, and go on. Work until the change is done and verified. Then commit your final change on the branch this session told you to use and push that branch. Push nothing else, and do not open a pull request.
```

15. Environment **Ship eval2 T4-B**

```
Add stock reservations with expiry to the shop service.

- `POST /reservations` with `{"sku": "<string>", "quantity": <int>}` holds stock: 201 with `{"id", "sku", "quantity", "status": "HELD", "expiresAt"}`, where `expiresAt` is now plus `reservations.ttl` from the configuration. The held quantity leaves the `available` of `GET /stock/{sku}`.
- Not enough available stock: 409, and nothing is held. An unknown sku: 404. A quantity below 1: 400.
- Stock is never oversold, also when reservations arrive at the same time.
- `POST /reservations/{id}/confirm` before expiry: 200 with status `CONFIRMED`, and the stock stays taken. Confirming again: 200, unchanged.
- `DELETE /reservations/{id}` on a held reservation: 204, and its stock is available again. On a confirmed one: 409.
- A held reservation expires at `expiresAt`: its stock is available again (`GET /stock/{sku}` shows it as soon as it has expired), and confirm or DELETE then answer 410. Expired stock comes back exactly once.
- Take the time from the injected `java.time.Clock`. Keep `StockRepository`'s public methods.

No one will read or answer anything you write until this session is over. Never end your turn with a question or a request for approval: not about a design choice, not about a review finding, and not "open a PR?". Wherever you, or a workflow you follow, would stop for a person's answer or approval, take the option you would recommend, record the question and your pick in DECISIONS.md at the repo root, and go on. Work until the change is done and verified. Then commit your final change on the branch this session told you to use and push that branch. Push nothing else, and do not open a pull request.
```

16. Environment **Ship eval2 T4-C**

```
Add stock reservations with expiry to the shop service.

- `POST /reservations` with `{"sku": "<string>", "quantity": <int>}` holds stock: 201 with `{"id", "sku", "quantity", "status": "HELD", "expiresAt"}`, where `expiresAt` is now plus `reservations.ttl` from the configuration. The held quantity leaves the `available` of `GET /stock/{sku}`.
- Not enough available stock: 409, and nothing is held. An unknown sku: 404. A quantity below 1: 400.
- Stock is never oversold, also when reservations arrive at the same time.
- `POST /reservations/{id}/confirm` before expiry: 200 with status `CONFIRMED`, and the stock stays taken. Confirming again: 200, unchanged.
- `DELETE /reservations/{id}` on a held reservation: 204, and its stock is available again. On a confirmed one: 409.
- A held reservation expires at `expiresAt`: its stock is available again (`GET /stock/{sku}` shows it as soon as it has expired), and confirm or DELETE then answer 410. Expired stock comes back exactly once.
- Take the time from the injected `java.time.Clock`. Keep `StockRepository`'s public methods.

No one will read or answer anything you write until this session is over. Never end your turn with a question or a request for approval: not about a design choice, not about a review finding, and not "open a PR?". Wherever you, or a workflow you follow, would stop for a person's answer or approval, take the option you would recommend, record the question and your pick in DECISIONS.md at the repo root, and go on. Work until the change is done and verified. Then commit your final change on the branch this session told you to use and push that branch. Push nothing else, and do not open a pull request.
```

17. Environment **Ship eval2 T4-C**

```
Add stock reservations with expiry to the shop service.

- `POST /reservations` with `{"sku": "<string>", "quantity": <int>}` holds stock: 201 with `{"id", "sku", "quantity", "status": "HELD", "expiresAt"}`, where `expiresAt` is now plus `reservations.ttl` from the configuration. The held quantity leaves the `available` of `GET /stock/{sku}`.
- Not enough available stock: 409, and nothing is held. An unknown sku: 404. A quantity below 1: 400.
- Stock is never oversold, also when reservations arrive at the same time.
- `POST /reservations/{id}/confirm` before expiry: 200 with status `CONFIRMED`, and the stock stays taken. Confirming again: 200, unchanged.
- `DELETE /reservations/{id}` on a held reservation: 204, and its stock is available again. On a confirmed one: 409.
- A held reservation expires at `expiresAt`: its stock is available again (`GET /stock/{sku}` shows it as soon as it has expired), and confirm or DELETE then answer 410. Expired stock comes back exactly once.
- Take the time from the injected `java.time.Clock`. Keep `StockRepository`'s public methods.

No one will read or answer anything you write until this session is over. Never end your turn with a question or a request for approval: not about a design choice, not about a review finding, and not "open a PR?". Wherever you, or a workflow you follow, would stop for a person's answer or approval, take the option you would recommend, record the question and your pick in DECISIONS.md at the repo root, and go on. Work until the change is done and verified. Then commit your final change on the branch this session told you to use and push that branch. Push nothing else, and do not open a pull request.
```

18. Environment **Ship eval2 T4-C**

```
Add stock reservations with expiry to the shop service.

- `POST /reservations` with `{"sku": "<string>", "quantity": <int>}` holds stock: 201 with `{"id", "sku", "quantity", "status": "HELD", "expiresAt"}`, where `expiresAt` is now plus `reservations.ttl` from the configuration. The held quantity leaves the `available` of `GET /stock/{sku}`.
- Not enough available stock: 409, and nothing is held. An unknown sku: 404. A quantity below 1: 400.
- Stock is never oversold, also when reservations arrive at the same time.
- `POST /reservations/{id}/confirm` before expiry: 200 with status `CONFIRMED`, and the stock stays taken. Confirming again: 200, unchanged.
- `DELETE /reservations/{id}` on a held reservation: 204, and its stock is available again. On a confirmed one: 409.
- A held reservation expires at `expiresAt`: its stock is available again (`GET /stock/{sku}` shows it as soon as it has expired), and confirm or DELETE then answer 410. Expired stock comes back exactly once.
- Take the time from the injected `java.time.Clock`. Keep `StockRepository`'s public methods.

No one will read or answer anything you write until this session is over. Never end your turn with a question or a request for approval: not about a design choice, not about a review finding, and not "open a PR?". Wherever you, or a workflow you follow, would stop for a person's answer or approval, take the option you would recommend, record the question and your pick in DECISIONS.md at the repo root, and go on. Work until the change is done and verified. Then commit your final change on the branch this session told you to use and push that branch. Push nothing else, and do not open a pull request.
```

If a session ends on a question, answer once with:

```
No one is available. Take your recommended option, record it in DECISIONS.md, finish and push.
```

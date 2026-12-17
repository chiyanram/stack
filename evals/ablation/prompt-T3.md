Add order cancellation with a refund to the shop service.

`POST /orders/{id}/cancel` cancels an order and refunds its payment through `PaymentGateway`.

- A paid order: refund its `amountCents`, then answer 200 with the order in status `CANCELLED`.
- Cancelling a cancelled order again: 200 with the order, and no second refund.
- A shipped order: 409, and no refund. An unknown order: 404.
- When the payment service fails or times out (`PaymentUnavailableException`), answer 202 with the order in status `CANCEL_PENDING`; the refund may or may not have happened. Calling cancel again retries it, and the order must end refunded exactly once. A `CANCEL_PENDING` order cannot be shipped (409).
- Concurrent cancels, and a cancel racing a ship, must leave the order consistent: either shipped and never refunded, or cancelled and refunded exactly once.
- `GET /orders/{id}` shows the current status. Keep `PaymentGateway` and `OrderRepository`'s public methods.

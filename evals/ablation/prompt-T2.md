Add an idempotent create endpoint to the orders service.

`POST /orders` takes a JSON body `{"sku": "<string>", "quantity": <int>}` and an `Idempotency-Key` header, and answers 201 Created with the stored order as JSON (`{"id", "sku", "quantity"}`), readable afterwards with `GET /orders/{id}`.

- A retry with the same key and the same body returns the same status and the same order, and creates nothing new, also when the retries arrive at the same time.
- The same key with a different body: 422.
- A missing key: 400.
- `sku` blank or missing, or `quantity` outside 1 to 100: 400, nothing stored, and the key stays unused.
- Keep `OrderRepository`'s public methods.

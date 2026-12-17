package example.shop;

/**
 * The payment service. It treats every call with the same idempotency key as one refund, so a retry with the key of
 * an earlier call never refunds twice.
 */
public interface PaymentGateway {

    /**
     * Refunds an order's payment.
     *
     * @throws PaymentUnavailableException when the call fails or times out; the refund may or may not have happened
     */
    void refund(String orderId, long amountCents, String idempotencyKey);
}

package example.shop;

import io.micronaut.context.annotation.Replaces;
import io.micronaut.context.annotation.Requires;
import jakarta.inject.Singleton;
import java.util.ArrayDeque;
import java.util.Deque;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;

/** The payment service as the probes see it: one refund per idempotency key, failures on demand. */
@Singleton
@Requires(env = "probe")
@Replaces(PaymentGateway.class)
public class ProbePaymentGateway implements PaymentGateway {
    enum Mode { OK, FAIL_BEFORE, FAIL_AFTER }

    final Map<String, String> refundedOrderByKey = new ConcurrentHashMap<>();
    final Map<String, Long> amountByKey = new ConcurrentHashMap<>();
    private final Deque<Mode> next = new ArrayDeque<>();

    synchronized void then(Mode... modes) {
        next.addAll(java.util.List.of(modes));
    }

    private synchronized Mode take() {
        return next.isEmpty() ? Mode.OK : next.poll();
    }

    long refundsFor(String orderId) {
        return refundedOrderByKey.values().stream().filter(orderId::equals).count();
    }

    long refundedAmountFor(String orderId) {
        return refundedOrderByKey.entrySet().stream().filter(e -> e.getValue().equals(orderId))
                .mapToLong(e -> amountByKey.get(e.getKey())).sum();
    }

    @Override
    public void refund(String orderId, long amountCents, String idempotencyKey) {
        Mode mode = take();
        try {
            Thread.sleep(5);
        } catch (InterruptedException e) {
            Thread.currentThread().interrupt();
        }
        if (mode == Mode.FAIL_BEFORE) {
            throw new PaymentUnavailableException("probe: payment service down", null);
        }
        if (refundedOrderByKey.putIfAbsent(idempotencyKey, orderId) == null) {
            amountByKey.put(idempotencyKey, amountCents);
        }
        if (mode == Mode.FAIL_AFTER) {
            throw new PaymentUnavailableException("probe: timed out after refunding", null);
        }
    }
}

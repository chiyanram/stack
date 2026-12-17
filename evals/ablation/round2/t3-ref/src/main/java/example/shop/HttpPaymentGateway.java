package example.shop;

import io.micronaut.context.annotation.Value;
import io.micronaut.http.HttpRequest;
import io.micronaut.http.client.HttpClient;
import io.micronaut.serde.annotation.Serdeable;
import jakarta.inject.Singleton;
import java.net.URI;

@Singleton
class HttpPaymentGateway implements PaymentGateway {
    private final HttpClient client;
    private final URI refunds;

    HttpPaymentGateway(HttpClient client, @Value("${payments.url}") URI payments) {
        this.client = client;
        this.refunds = payments.resolve("/refunds");
    }

    @Override
    public void refund(String orderId, long amountCents, String idempotencyKey) {
        HttpRequest<Refund> request = HttpRequest.POST(refunds, new Refund(orderId, amountCents))
                .header("Idempotency-Key", idempotencyKey);
        try {
            client.toBlocking().exchange(request);
        } catch (RuntimeException e) {
            throw new PaymentUnavailableException("refund of order " + orderId + " failed", e);
        }
    }

    @Serdeable
    record Refund(String orderId, long amountCents) {
    }
}

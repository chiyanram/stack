package example.shop;

import io.micronaut.serde.annotation.Serdeable;
import java.time.Instant;

@Serdeable
public record Reservation(String id, String sku, int quantity, String status, Instant expiresAt) {
    Reservation with(String next) {
        return new Reservation(id, sku, quantity, next, expiresAt);
    }
}

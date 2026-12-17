package example.shop;

import io.micronaut.serde.annotation.Serdeable;

@Serdeable
public record Order(String id, String sku, int quantity, long amountCents, OrderStatus status) {

    Order withStatus(OrderStatus next) {
        return new Order(id, sku, quantity, amountCents, next);
    }
}

package example.shop;

import jakarta.inject.Singleton;
import java.util.Map;
import java.util.Optional;
import java.util.UUID;
import java.util.concurrent.ConcurrentHashMap;

@Singleton
public class OrderRepository {
    private final Map<String, Order> orders = new ConcurrentHashMap<>();

    public Order create(String sku, int quantity, long amountCents) {
        Order order = new Order(UUID.randomUUID().toString(), sku, quantity, amountCents, OrderStatus.PAID);
        orders.put(order.id(), order);
        return order;
    }

    public Optional<Order> find(String id) {
        return Optional.ofNullable(orders.get(id));
    }

    public void update(Order order) {
        orders.put(order.id(), order);
    }
}

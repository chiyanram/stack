package example.shop;

import jakarta.inject.Singleton;
import java.util.Map;
import java.util.OptionalInt;
import java.util.concurrent.ConcurrentHashMap;

@Singleton
public class StockRepository {
    private final Map<String, Integer> available = new ConcurrentHashMap<>();

    public void put(String sku, int quantity) {
        available.put(sku, quantity);
    }

    public OptionalInt available(String sku) {
        Integer quantity = available.get(sku);
        return quantity == null ? OptionalInt.empty() : OptionalInt.of(quantity);
    }

    void add(String sku, int delta) {
        available.merge(sku, delta, Integer::sum);
    }
}

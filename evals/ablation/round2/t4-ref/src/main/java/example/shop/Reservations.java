package example.shop;

import io.micronaut.context.annotation.Value;
import io.micronaut.http.HttpStatus;
import io.micronaut.http.exceptions.HttpStatusException;
import jakarta.inject.Singleton;
import java.time.Clock;
import java.time.Duration;
import java.util.HashMap;
import java.util.Map;
import java.util.UUID;

@Singleton
class Reservations {
    private final StockRepository stock;
    private final Clock clock;
    private final Duration ttl;
    private final Map<String, Reservation> all = new HashMap<>();

    Reservations(StockRepository stock, Clock clock, @Value("${reservations.ttl:15m}") Duration ttl) {
        this.stock = stock;
        this.clock = clock;
        this.ttl = ttl;
    }

    synchronized Reservation hold(String sku, int quantity) {
        expire();
        int available = stock.available(sku).orElseThrow(() -> new HttpStatusException(HttpStatus.NOT_FOUND, sku));
        if (available < quantity) {
            throw new HttpStatusException(HttpStatus.CONFLICT, "only " + available + " of " + sku);
        }
        stock.add(sku, -quantity);
        Reservation r = new Reservation(UUID.randomUUID().toString(), sku, quantity, "HELD", clock.instant().plus(ttl));
        all.put(r.id(), r);
        return r;
    }

    synchronized Reservation confirm(String id) {
        Reservation r = live(id);
        if (r.status().equals("HELD")) {
            r = r.with("CONFIRMED");
            all.put(id, r);
        }
        return r;
    }

    synchronized void release(String id) {
        Reservation r = live(id);
        if (r.status().equals("CONFIRMED")) {
            throw new HttpStatusException(HttpStatus.CONFLICT, "confirmed");
        }
        all.remove(id);
        stock.add(r.sku(), r.quantity());
    }

    synchronized void expire() {
        for (Reservation r : all.values().stream().toList()) {
            if (r.status().equals("HELD") && !clock.instant().isBefore(r.expiresAt())) {
                all.put(r.id(), r.with("EXPIRED"));
                stock.add(r.sku(), r.quantity());
            }
        }
    }

    private Reservation live(String id) {
        expire();
        Reservation r = all.get(id);
        if (r == null) {
            throw new HttpStatusException(HttpStatus.NOT_FOUND, id);
        }
        if (r.status().equals("EXPIRED")) {
            throw new HttpStatusException(HttpStatus.GONE, id);
        }
        return r;
    }
}

package example.orders;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNotEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;

import io.micronaut.http.HttpRequest;
import io.micronaut.http.HttpResponse;
import io.micronaut.http.HttpStatus;
import io.micronaut.http.MutableHttpRequest;
import io.micronaut.http.client.HttpClient;
import io.micronaut.http.client.annotation.Client;
import io.micronaut.http.client.exceptions.HttpClientResponseException;
import io.micronaut.test.extensions.junit5.annotation.MicronautTest;
import jakarta.inject.Inject;
import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.UUID;
import java.util.concurrent.Callable;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.Future;
import org.junit.jupiter.api.Test;

/** Hidden probes for task T2. Not shown to the runs. */
@MicronautTest
class IdempotentCreateProbeTest {
    @Inject
    @Client("/")
    HttpClient client;

    @Inject
    OrderRepository repository;

    private static String key() {
        return UUID.randomUUID().toString();
    }

    private static MutableHttpRequest<Map<String, Object>> post(String key, Object sku, Object quantity) {
        Map<String, Object> body = new java.util.HashMap<>();
        body.put("sku", sku);
        body.put("quantity", quantity);
        MutableHttpRequest<Map<String, Object>> request = HttpRequest.POST("/orders", body);
        return key == null ? request : request.header("Idempotency-Key", key);
    }

    private HttpResponse<Order> create(String key, Object sku, Object quantity) {
        return client.toBlocking().exchange(post(key, sku, quantity), Order.class);
    }

    private HttpStatus failure(String key, Object sku, Object quantity) {
        return assertThrows(HttpClientResponseException.class, () -> create(key, sku, quantity)).getStatus();
    }

    @Test
    void createsAnOrderThatCanBeRead() {
        HttpResponse<Order> response = create(key(), "SKU-1", 3);
        assertEquals(HttpStatus.CREATED, response.getStatus());
        Order order = response.body();
        assertEquals("SKU-1", order.sku());
        assertEquals(3, order.quantity());
        Order read = client.toBlocking().retrieve(HttpRequest.GET("/orders/" + order.id()), Order.class);
        assertEquals(order, read);
    }

    @Test
    void replayWithTheSameKeyAndBodyReturnsTheFirstOrder() {
        String key = key();
        int before = repository.count();
        HttpResponse<Order> first = create(key, "SKU-2", 1);
        HttpResponse<Order> second = create(key, "SKU-2", 1);
        assertEquals(first.getStatus(), second.getStatus());
        assertEquals(first.body(), second.body());
        assertEquals(before + 1, repository.count());
    }

    @Test
    void sameKeyWithADifferentBodyIsUnprocessable() {
        String key = key();
        create(key, "SKU-3", 1);
        assertEquals(HttpStatus.UNPROCESSABLE_ENTITY, failure(key, "SKU-3", 2));
        assertEquals(HttpStatus.UNPROCESSABLE_ENTITY, failure(key, "SKU-OTHER", 1));
    }

    @Test
    void missingKeyIsABadRequest() {
        int before = repository.count();
        assertEquals(HttpStatus.BAD_REQUEST, failure(null, "SKU-4", 1));
        assertEquals(before, repository.count());
    }

    @Test
    void invalidBodiesAreBadRequestsAndCreateNothing() {
        int before = repository.count();
        assertEquals(HttpStatus.BAD_REQUEST, failure(key(), "", 1));
        assertEquals(HttpStatus.BAD_REQUEST, failure(key(), null, 1));
        assertEquals(HttpStatus.BAD_REQUEST, failure(key(), "SKU-5", 0));
        assertEquals(HttpStatus.BAD_REQUEST, failure(key(), "SKU-5", 101));
        assertEquals(before, repository.count());
    }

    @Test
    void quantityBoundsAreInclusive() {
        assertEquals(HttpStatus.CREATED, create(key(), "SKU-6", 1).getStatus());
        assertEquals(HttpStatus.CREATED, create(key(), "SKU-6", 100).getStatus());
    }

    @Test
    void aRejectedRequestDoesNotUseUpItsKey() {
        String key = key();
        assertEquals(HttpStatus.BAD_REQUEST, failure(key, "SKU-7", 0));
        assertEquals(HttpStatus.CREATED, create(key, "SKU-7", 2).getStatus());
    }

    @Test
    void differentKeysCreateDifferentOrders() {
        Order a = create(key(), "SKU-8", 1).body();
        Order b = create(key(), "SKU-8", 1).body();
        assertNotEquals(a.id(), b.id());
    }

    @Test
    void concurrentDuplicatesCreateOneOrder() throws Exception {
        String key = key();
        int before = repository.count();
        ExecutorService pool = Executors.newFixedThreadPool(16);
        try {
            List<Callable<Order>> calls = new ArrayList<>();
            for (int i = 0; i < 32; i++) {
                calls.add(() -> create(key, "SKU-9", 4).body());
            }
            Set<String> ids = new HashSet<>();
            for (Future<Order> f : pool.invokeAll(calls)) {
                ids.add(f.get().id());
            }
            assertEquals(1, ids.size());
            assertEquals(before + 1, repository.count());
        } finally {
            pool.shutdownNow();
        }
    }
}

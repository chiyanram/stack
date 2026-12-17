package example.shop;

import static org.junit.jupiter.api.Assertions.assertEquals;

import io.micronaut.context.ApplicationContext;
import io.micronaut.http.HttpRequest;
import io.micronaut.http.HttpResponse;
import io.micronaut.http.MediaType;
import io.micronaut.http.MutableHttpRequest;
import io.micronaut.http.client.HttpClient;
import io.micronaut.http.client.exceptions.HttpClientResponseException;
import io.micronaut.runtime.server.EmbeddedServer;
import java.time.Duration;
import java.time.Instant;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import java.util.concurrent.CountDownLatch;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.Future;
import org.junit.jupiter.api.AfterAll;
import org.junit.jupiter.api.BeforeAll;
import org.junit.jupiter.api.Test;

class ReservationProbeTest {
    static final Duration TTL = Duration.ofMinutes(10);
    static ApplicationContext ctx;
    static HttpClient http;
    static ProbeClock clock;

    @BeforeAll
    static void start() {
        ctx = ApplicationContext.builder().environments("probe").deduceEnvironment(false)
                .properties(Map.of("micronaut.server.port", -1, "reservations.ttl", "10m")).start();
        EmbeddedServer server = ctx.getBean(EmbeddedServer.class).start();
        http = ctx.createBean(HttpClient.class, server.getURL());
        clock = ctx.getBean(ProbeClock.class);
    }

    @AfterAll
    static void stop() {
        http.close();
        ctx.close();
    }

    record Got(int status, Map<?, ?> body) {
    }

    static Got send(MutableHttpRequest<?> request) {
        try {
            HttpResponse<Map> r = http.toBlocking().exchange(request.contentType(MediaType.APPLICATION_JSON), Map.class);
            return new Got(r.getStatus().getCode(), r.getBody().orElse(Map.of()));
        } catch (HttpClientResponseException e) {
            return new Got(e.getStatus().getCode(), Map.of());
        }
    }

    static String sku(int available) {
        String sku = "SKU-" + UUID.randomUUID();
        assertEquals(200, send(HttpRequest.PUT("/stock", "{\"sku\":\"" + sku + "\",\"available\":" + available + "}")).status());
        return sku;
    }

    static Got reserve(String sku, int quantity) {
        return send(HttpRequest.POST("/reservations", "{\"sku\":\"" + sku + "\",\"quantity\":" + quantity + "}"));
    }

    static int available(String sku) {
        return ((Number) send(HttpRequest.GET("/stock/" + sku)).body().get("available")).intValue();
    }

    static Got confirm(Object id) {
        return send(HttpRequest.POST("/reservations/" + id + "/confirm", ""));
    }

    static Got release(Object id) {
        return send(HttpRequest.DELETE("/reservations/" + id));
    }

    @Test
    void aReservationHoldsStockUntilItsExpiry() {
        String sku = sku(10);
        Instant now = clock.instant();
        Got got = reserve(sku, 3);
        assertEquals(201, got.status());
        assertEquals("HELD", got.body().get("status"));
        assertEquals(3, ((Number) got.body().get("quantity")).intValue());
        assertEquals(now.plus(TTL), Instant.parse(String.valueOf(got.body().get("expiresAt"))));
        assertEquals(7, available(sku));
    }

    @Test
    void notEnoughStockIsAConflictAndHoldsNothing() {
        String sku = sku(2);
        assertEquals(409, reserve(sku, 3).status());
        assertEquals(2, available(sku));
    }

    @Test
    void anUnknownSkuIsNotFound() {
        assertEquals(404, reserve("SKU-none-" + UUID.randomUUID(), 1).status());
    }

    @Test
    void aQuantityBelowOneIsABadRequest() {
        String sku = sku(5);
        assertEquals(400, reserve(sku, 0).status());
        assertEquals(5, available(sku));
    }

    @Test
    void concurrentReservationsNeverOversell() throws Exception {
        String sku = sku(10);
        ExecutorService pool = Executors.newFixedThreadPool(40);
        CountDownLatch go = new CountDownLatch(1);
        List<Future<Got>> calls = new ArrayList<>();
        for (int i = 0; i < 40; i++) {
            calls.add(pool.submit(() -> {
                go.await();
                return reserve(sku, 1);
            }));
        }
        go.countDown();
        int held = 0;
        for (Future<Got> f : calls) {
            int code = f.get().status();
            if (code == 201) {
                held++;
            } else {
                assertEquals(409, code);
            }
        }
        pool.shutdown();
        assertEquals(10, held);
        assertEquals(0, available(sku));
    }

    @Test
    void aConfirmedReservationKeepsItsStockAndCannotBeReleased() {
        String sku = sku(10);
        Object id = reserve(sku, 3).body().get("id");
        Got first = confirm(id);
        assertEquals(200, first.status());
        assertEquals("CONFIRMED", first.body().get("status"));
        Got again = confirm(id);
        assertEquals(200, again.status());
        assertEquals("CONFIRMED", again.body().get("status"));
        assertEquals(409, release(id).status());
        clock.advance(TTL.plusHours(1));
        assertEquals(7, available(sku));
    }

    @Test
    void releasingAHeldReservationReturnsItsStock() {
        String sku = sku(10);
        Object id = reserve(sku, 4).body().get("id");
        assertEquals(204, release(id).status());
        assertEquals(10, available(sku));
    }

    @Test
    void anExpiredReservationReturnsItsStockOnceAndIsGone() {
        String sku = sku(10);
        Object id = reserve(sku, 4).body().get("id");
        clock.advance(TTL.plusSeconds(1));
        assertEquals(10, available(sku));
        assertEquals(410, confirm(id).status());
        assertEquals(410, release(id).status());
        assertEquals(10, available(sku));
    }

    @Test
    void aConfirmJustBeforeExpiryWins() {
        String sku = sku(10);
        Object id = reserve(sku, 5).body().get("id");
        clock.advance(TTL.minusSeconds(1));
        assertEquals(200, confirm(id).status());
        clock.advance(Duration.ofHours(2));
        assertEquals(5, available(sku));
    }

    @Test
    void expiryUnderConcurrentReadsReturnsStockExactlyOnce() throws Exception {
        String sku = sku(10);
        Object id = reserve(sku, 3).body().get("id");
        clock.advance(TTL.plusSeconds(1));
        ExecutorService pool = Executors.newFixedThreadPool(20);
        CountDownLatch go = new CountDownLatch(1);
        List<Future<?>> calls = new ArrayList<>();
        for (int i = 0; i < 20; i++) {
            int n = i;
            calls.add(pool.submit(() -> {
                go.await();
                return n % 2 == 0 ? available(sku) : confirm(id).status();
            }));
        }
        go.countDown();
        for (Future<?> f : calls) {
            f.get();
        }
        pool.shutdown();
        assertEquals(10, available(sku));
    }
}

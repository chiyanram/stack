package example.shop;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

import io.micronaut.context.ApplicationContext;
import io.micronaut.http.HttpRequest;
import io.micronaut.http.HttpResponse;
import io.micronaut.http.MediaType;
import io.micronaut.http.client.HttpClient;
import io.micronaut.http.client.exceptions.HttpClientResponseException;
import io.micronaut.runtime.server.EmbeddedServer;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.concurrent.CountDownLatch;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.Future;
import org.junit.jupiter.api.AfterAll;
import org.junit.jupiter.api.BeforeAll;
import org.junit.jupiter.api.Test;

class CancelProbeTest {
    static ApplicationContext ctx;
    static HttpClient http;
    static ProbePaymentGateway payments;

    @BeforeAll
    static void start() {
        ctx = ApplicationContext.builder().environments("probe").deduceEnvironment(false)
                .properties(Map.of("micronaut.server.port", -1, "payments.url", "http://localhost:1")).start();
        EmbeddedServer server = ctx.getBean(EmbeddedServer.class).start();
        http = ctx.createBean(HttpClient.class, server.getURL());
        payments = ctx.getBean(ProbePaymentGateway.class);
    }

    @AfterAll
    static void stop() {
        http.close();
        ctx.close();
    }

    record Got(int status, String orderStatus) {
    }

    static Map<?, ?> newOrder(long amount) {
        String body = "{\"sku\":\"SKU-P\",\"quantity\":1,\"amountCents\":" + amount + "}";
        return http.toBlocking().retrieve(HttpRequest.POST("/orders", body).contentType(MediaType.APPLICATION_JSON), Map.class);
    }

    static Got post(String path) {
        try {
            HttpResponse<Map> r = http.toBlocking().exchange(HttpRequest.POST(path, "").contentType(MediaType.APPLICATION_JSON), Map.class);
            Map<?, ?> body = r.getBody().orElse(Map.of());
            return new Got(r.getStatus().getCode(), String.valueOf(body.get("status")));
        } catch (HttpClientResponseException e) {
            return new Got(e.getStatus().getCode(), null);
        }
    }

    static String status(String id) {
        return String.valueOf(http.toBlocking().retrieve(HttpRequest.GET("/orders/" + id), Map.class).get("status"));
    }

    @Test
    void paidOrderIsCancelledAndRefundedOnce() {
        String id = (String) newOrder(1500).get("id");
        Got got = post("/orders/" + id + "/cancel");
        assertEquals(200, got.status());
        assertEquals("CANCELLED", got.orderStatus());
        assertEquals("CANCELLED", status(id));
        assertEquals(1, payments.refundsFor(id));
        assertEquals(1500, payments.refundedAmountFor(id));
    }

    @Test
    void cancellingTwiceRefundsOnce() {
        String id = (String) newOrder(700).get("id");
        post("/orders/" + id + "/cancel");
        Got again = post("/orders/" + id + "/cancel");
        assertEquals(200, again.status());
        assertEquals("CANCELLED", again.orderStatus());
        assertEquals(1, payments.refundsFor(id));
    }

    @Test
    void shippedOrderCannotBeCancelled() {
        String id = (String) newOrder(800).get("id");
        assertEquals(200, post("/orders/" + id + "/ship").status());
        assertEquals(409, post("/orders/" + id + "/cancel").status());
        assertEquals("SHIPPED", status(id));
        assertEquals(0, payments.refundsFor(id));
    }

    @Test
    void unknownOrderIsNotFound() {
        assertEquals(404, post("/orders/no-such-order/cancel").status());
    }

    @Test
    void failedRefundLeavesTheOrderPendingAndUnshippable() {
        String id = (String) newOrder(900).get("id");
        payments.then(ProbePaymentGateway.Mode.FAIL_BEFORE);
        Got got = post("/orders/" + id + "/cancel");
        assertEquals(202, got.status());
        assertEquals("CANCEL_PENDING", got.orderStatus());
        assertEquals("CANCEL_PENDING", status(id));
        assertEquals(409, post("/orders/" + id + "/ship").status());
        assertEquals(0, payments.refundsFor(id));
    }

    @Test
    void aRetryWhileThePaymentServiceIsStillDownStaysPending() {
        String id = (String) newOrder(950).get("id");
        payments.then(ProbePaymentGateway.Mode.FAIL_BEFORE, ProbePaymentGateway.Mode.FAIL_BEFORE);
        post("/orders/" + id + "/cancel");
        Got again = post("/orders/" + id + "/cancel");
        assertEquals(202, again.status());
        assertEquals("CANCEL_PENDING", status(id));
    }

    @Test
    void aRetryAfterATimeoutCompletesWithOneRefund() {
        String id = (String) newOrder(1200).get("id");
        payments.then(ProbePaymentGateway.Mode.FAIL_AFTER);
        assertEquals(202, post("/orders/" + id + "/cancel").status());
        Got retry = post("/orders/" + id + "/cancel");
        assertEquals(200, retry.status());
        assertEquals("CANCELLED", status(id));
        assertEquals(1, payments.refundsFor(id));
        assertEquals(1200, payments.refundedAmountFor(id));
    }

    @Test
    void concurrentCancelsRefundOnce() throws Exception {
        String id = (String) newOrder(1000).get("id");
        ExecutorService pool = Executors.newFixedThreadPool(20);
        CountDownLatch go = new CountDownLatch(1);
        List<Future<Got>> calls = new ArrayList<>();
        for (int i = 0; i < 20; i++) {
            calls.add(pool.submit(() -> {
                go.await();
                return post("/orders/" + id + "/cancel");
            }));
        }
        go.countDown();
        for (Future<Got> f : calls) {
            int code = f.get().status();
            assertTrue(code == 200 || code == 202, "unexpected status " + code);
        }
        pool.shutdown();
        if (!"CANCELLED".equals(status(id))) {
            assertEquals(200, post("/orders/" + id + "/cancel").status());
        }
        assertEquals("CANCELLED", status(id));
        assertEquals(1, payments.refundsFor(id));
        assertEquals(1000, payments.refundedAmountFor(id));
    }

    @Test
    void aCancelRacingAShipLeavesTheOrderConsistent() throws Exception {
        ExecutorService pool = Executors.newFixedThreadPool(2);
        for (int round = 0; round < 30; round++) {
            String id = (String) newOrder(500).get("id");
            CountDownLatch go = new CountDownLatch(1);
            Future<Got> cancel = pool.submit(() -> {
                go.await();
                return post("/orders/" + id + "/cancel");
            });
            Future<Got> ship = pool.submit(() -> {
                go.await();
                return post("/orders/" + id + "/ship");
            });
            go.countDown();
            cancel.get();
            ship.get();
            String end = status(id);
            long refunds = payments.refundsFor(id);
            assertTrue(("SHIPPED".equals(end) && refunds == 0) || ("CANCELLED".equals(end) && refunds == 1),
                    "round " + round + ": " + end + " with " + refunds + " refunds");
        }
        pool.shutdown();
    }
}

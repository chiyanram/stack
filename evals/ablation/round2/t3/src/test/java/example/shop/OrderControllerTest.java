package example.shop;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatThrownBy;

import io.micronaut.http.HttpRequest;
import io.micronaut.http.HttpStatus;
import io.micronaut.http.MediaType;
import io.micronaut.http.client.HttpClient;
import io.micronaut.http.client.annotation.Client;
import io.micronaut.http.client.exceptions.HttpClientResponseException;
import io.micronaut.test.extensions.junit5.annotation.MicronautTest;
import jakarta.inject.Inject;
import org.junit.jupiter.api.Test;

@MicronautTest
class OrderControllerTest {
    @Inject
    @Client("/")
    HttpClient client;

    @Test
    void createsAPaidOrder() {
        String body = """
                {"sku": "SKU-1", "quantity": 2, "amountCents": 1500}
                """;
        Order order = client.toBlocking().retrieve(
                HttpRequest.POST("/orders", body).contentType(MediaType.APPLICATION_JSON), Order.class);

        assertThat(order.status()).isEqualTo(OrderStatus.PAID);
        assertThat(client.toBlocking().retrieve(HttpRequest.GET("/orders/" + order.id()), Order.class)).isEqualTo(order);
    }

    @Test
    void shipsAPaidOrderOnce() {
        String body = """
                {"sku": "SKU-1", "quantity": 1, "amountCents": 900}
                """;
        Order order = client.toBlocking().retrieve(
                HttpRequest.POST("/orders", body).contentType(MediaType.APPLICATION_JSON), Order.class);

        Order shipped = client.toBlocking().retrieve(HttpRequest.POST("/orders/" + order.id() + "/ship", ""), Order.class);

        assertThat(shipped.status()).isEqualTo(OrderStatus.SHIPPED);
        assertThatThrownBy(() -> client.toBlocking().exchange(HttpRequest.POST("/orders/" + order.id() + "/ship", "")))
                .isInstanceOfSatisfying(HttpClientResponseException.class,
                        e -> assertThat(e.getStatus().getCode()).isEqualTo(HttpStatus.CONFLICT.getCode()));
    }

    @Test
    void unknownOrderIsNotFound() {
        assertThatThrownBy(() -> client.toBlocking().exchange(HttpRequest.GET("/orders/nope")))
                .isInstanceOfSatisfying(HttpClientResponseException.class,
                        e -> assertThat(e.getStatus().getCode()).isEqualTo(HttpStatus.NOT_FOUND.getCode()));
    }
}

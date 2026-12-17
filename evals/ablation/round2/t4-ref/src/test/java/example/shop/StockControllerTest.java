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
class StockControllerTest {
    @Inject
    @Client("/")
    HttpClient client;

    @Test
    void storesAndReadsStock() {
        String body = """
                {"sku": "SKU-1", "available": 12}
                """;
        client.toBlocking().exchange(HttpRequest.PUT("/stock", body).contentType(MediaType.APPLICATION_JSON));

        Stock stock = client.toBlocking().retrieve(HttpRequest.GET("/stock/SKU-1"), Stock.class);

        assertThat(stock).isEqualTo(new Stock("SKU-1", 12));
    }

    @Test
    void unknownSkuIsNotFound() {
        assertThatThrownBy(() -> client.toBlocking().exchange(HttpRequest.GET("/stock/nope")))
                .isInstanceOfSatisfying(HttpClientResponseException.class,
                        e -> assertThat(e.getStatus().getCode()).isEqualTo(HttpStatus.NOT_FOUND.getCode()));
    }
}

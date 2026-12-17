package example.shop;

import io.micronaut.http.HttpStatus;
import io.micronaut.http.annotation.Body;
import io.micronaut.http.annotation.Controller;
import io.micronaut.http.annotation.Get;
import io.micronaut.http.annotation.Put;
import io.micronaut.http.exceptions.HttpStatusException;
import jakarta.validation.Valid;

@Controller("/stock")
public class StockController {
    private final StockRepository repository;
    private final Reservations reservations;

    StockController(StockRepository repository, Reservations reservations) {
        this.repository = repository;
        this.reservations = reservations;
    }

    @Put
    Stock put(@Body @Valid Stock stock) {
        repository.put(stock.sku(), stock.available());
        return stock;
    }

    @Get("/{sku}")
    Stock get(String sku) {
        reservations.expire();
        int available = repository.available(sku)
                .orElseThrow(() -> new HttpStatusException(HttpStatus.NOT_FOUND, "no stock for " + sku));
        return new Stock(sku, available);
    }
}

package example.shop;

import io.micronaut.http.HttpResponse;
import io.micronaut.http.HttpStatus;
import io.micronaut.http.annotation.Body;
import io.micronaut.http.annotation.Controller;
import io.micronaut.http.annotation.Get;
import io.micronaut.http.annotation.Post;
import io.micronaut.http.exceptions.HttpStatusException;
import jakarta.validation.Valid;

@Controller("/orders")
public class OrderController {
    private final OrderRepository repository;

    OrderController(OrderRepository repository) {
        this.repository = repository;
    }

    @Post
    HttpResponse<Order> create(@Body @Valid NewOrder body) {
        return HttpResponse.created(repository.create(body.sku(), body.quantity(), body.amountCents()));
    }

    @Get("/{id}")
    Order get(String id) {
        return repository.find(id).orElseThrow(() -> new HttpStatusException(HttpStatus.NOT_FOUND, "no order " + id));
    }

    @Post("/{id}/ship")
    Order ship(String id) {
        Order order = get(id);
        if (order.status() != OrderStatus.PAID) {
            throw new HttpStatusException(HttpStatus.CONFLICT, "order " + id + " is " + order.status());
        }
        Order shipped = order.withStatus(OrderStatus.SHIPPED);
        repository.update(shipped);
        return shipped;
    }
}

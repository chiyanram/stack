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
    private final PaymentGateway payments;

    OrderController(OrderRepository repository, PaymentGateway payments) {
        this.repository = repository;
        this.payments = payments;
    }

    @Post
    HttpResponse<Order> create(@Body @Valid NewOrder body) {
        return HttpResponse.created(repository.create(body.sku(), body.quantity(), body.amountCents()));
    }

    @Get("/{id}")
    Order get(String id) {
        return repository.find(id).orElseThrow(() -> notFound(id));
    }

    @Post("/{id}/ship")
    Order ship(String id) {
        return repository.change(id, o -> {
            if (o.status() != OrderStatus.PAID) {
                throw new HttpStatusException(HttpStatus.CONFLICT, "order " + id + " is " + o.status());
            }
            return o.withStatus(OrderStatus.SHIPPED);
        }).orElseThrow(() -> notFound(id));
    }

    @Post("/{id}/cancel")
    HttpResponse<Order> cancel(String id) {
        Order pending = repository.change(id, o -> switch (o.status()) {
            case SHIPPED -> throw new HttpStatusException(HttpStatus.CONFLICT, "order " + id + " is shipped");
            case CANCELLED -> o;
            case PAID, CANCEL_PENDING -> o.withStatus(OrderStatus.CANCEL_PENDING);
        }).orElseThrow(() -> notFound(id));
        if (pending.status() == OrderStatus.CANCELLED) {
            return HttpResponse.ok(pending);
        }
        try {
            payments.refund(id, pending.amountCents(), "refund-" + id);
        } catch (PaymentUnavailableException e) {
            return HttpResponse.accepted().body(get(id));
        }
        return HttpResponse.ok(repository.change(id, o -> o.withStatus(OrderStatus.CANCELLED)).orElseThrow());
    }

    private static HttpStatusException notFound(String id) {
        return new HttpStatusException(HttpStatus.NOT_FOUND, "no order " + id);
    }
}

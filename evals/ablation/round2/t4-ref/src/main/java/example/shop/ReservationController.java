package example.shop;

import io.micronaut.http.HttpResponse;
import io.micronaut.http.annotation.Body;
import io.micronaut.http.annotation.Controller;
import io.micronaut.http.annotation.Delete;
import io.micronaut.http.annotation.Post;
import io.micronaut.http.annotation.Status;
import io.micronaut.http.HttpStatus;
import jakarta.validation.Valid;

@Controller("/reservations")
class ReservationController {
    private final Reservations reservations;

    ReservationController(Reservations reservations) {
        this.reservations = reservations;
    }

    @Post
    HttpResponse<Reservation> hold(@Body @Valid NewReservation body) {
        return HttpResponse.created(reservations.hold(body.sku(), body.quantity()));
    }

    @Post("/{id}/confirm")
    Reservation confirm(String id) {
        return reservations.confirm(id);
    }

    @Delete("/{id}")
    @Status(HttpStatus.NO_CONTENT)
    void release(String id) {
        reservations.release(id);
    }
}

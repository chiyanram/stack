package example.shop;

import io.micronaut.serde.annotation.Serdeable;
import jakarta.validation.constraints.Min;
import jakarta.validation.constraints.NotBlank;

@Serdeable
public record NewReservation(@NotBlank String sku, @Min(1) int quantity) {
}

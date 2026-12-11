package com.example.rates;

import static org.assertj.core.api.Assertions.assertThat;

import java.math.BigDecimal;
import org.junit.jupiter.api.Test;

class RateFormatterAcceptanceTest {

    @Test
    void showsFourDecimals() {
        assertThat(RateFormatter.format(new BigDecimal("1.08349"))).isEqualTo("1.0835");
    }

    @Test
    void roundsHalfUpAtTheFourthDecimal() {
        assertThat(RateFormatter.format(new BigDecimal("0.12345"))).isEqualTo("0.1235");
    }

    @Test
    void padsAWholeRate() {
        assertThat(RateFormatter.format(new BigDecimal("2"))).isEqualTo("2.0000");
    }
}

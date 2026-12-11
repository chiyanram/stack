# Good and Bad Tests

## Good

Tests observable behaviour through the module's interface (the test sits in the same package, so package-private
is enough). The name is `should<Outcome>When<Trigger>`; one `assertThat` chain per outcome.

```java
@Test
void shouldBookInvoiceWhenMessageIsValid() {
    final var message = new InvoiceReceived("INV-1", "ACME", new BigDecimal("150.00"));

    final var result = invoices.handle(message);

    assertThat(result).isEqualTo(new HandleResult.Booked("INV-1"));
}
```

## Bad: implementation detail

`InvoiceValidator` is our own class, not a boundary. The test breaks on a refactor that keeps the behaviour.

```java
@Test
void shouldCallValidatorWhenHandlingInvoice() {
    final var validator = mock(InvoiceValidator.class);
    final var invoices = new InvoiceHandler(validator, ledger);

    invoices.handle(message);

    verify(validator).validate(message);
}
```

Also bad: a private method widened for a test, `times(n)` or `InOrder` on our own classes, a name that says how.

## Bad: tautological

The expected value is recomputed the way the code computes it, so the test passes by construction.

```java
final var expected = lines.stream().map(InvoiceLine::amount).reduce(BigDecimal.ZERO, BigDecimal::add);

assertThat(Invoice.total(lines)).isEqualTo(expected);
```

Good: an independent literal.

```java
assertThat(Invoice.total(lines)).isEqualByComparingTo("15.00");
```

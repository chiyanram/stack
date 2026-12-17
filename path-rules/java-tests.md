---
paths: "**/src/test/**/*.java,**/src/integrationTest/**/*.java,**/src/testFixtures/**/*.java"
---
# Java tests

- Assert with AssertJ: `assertThat(actual).isEqualTo(expected)`, and `assertThatThrownBy(() -> ...).isInstanceOf(...)` for an exception. Never import JUnit `Assertions` or Hamcrest.
- Write JSON as a text block (`"""`), one field per line, formatted as JSON. Never an escaped one-line string or `+`-joined literals.

Ship's checks (`house-style.py`) and the Java guardrails (ArchUnit `assertjOnly`, Checkstyle `jsonTextBlock`) fail on both.

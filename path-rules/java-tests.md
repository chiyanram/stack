---
paths: "**/src/test/**/*.java,**/src/integrationTest/**/*.java,**/src/testFixtures/**/*.java"
---
# Java tests

- Assert with AssertJ: `assertThat(actual).isEqualTo(expected)`, and `assertThatThrownBy(() -> ...).isInstanceOf(...)` for an exception. Never import JUnit `Assertions` or Hamcrest.
- Name a test `should<Outcome>When<Trigger>`, for example `shouldCreateOneOrderWhenRetriedWithSameKey`.
- Lay out a test body as arrange, act and assert blocks, each separated by one blank line, with no blank line inside a block and no `// given`, `// when` or `// then` comments.
- Write JSON as a text block (`"""`), one field per line, formatted as JSON. Never an escaped one-line string or `+`-joined literals.

Where a repo runs the Java guardrails, they fail on all four: ArchUnit `assertjOnly` and `testNamesSayOutcomeAndTrigger`, `TestLayoutTest`, and Checkstyle `jsonTextBlock`. Ship's checks (`house-style.py`) fail on the AssertJ and JSON lines in every repo.

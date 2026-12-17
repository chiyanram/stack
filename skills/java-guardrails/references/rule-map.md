# Which rule each check enforces

A pack rule's `[enforced: tool:check]` tag names one row here. `tool` is what the profile's `guardrails:` line lists.

```
java-style: switch over sealed type or enum has no default      → PMD:ExhaustiveSwitchHasDefault
java-style: typed exception, never bare RuntimeException         → ArchUnit:NO_CLASSES_SHOULD_THROW_GENERIC_EXCEPTIONS
java-style: package-private by default (convention: only api)    → ArchUnit:publicOnlyInApi (frozen)
java-style: pure decisions; I/O classes apart (domain → io)      → ArchUnit:domainDoesNotDependOnIo (frozen)
java-style: final var locals                                     → Checkstyle:FinalLocalVariable (incl. for-each)
java-style: final parameters                                     → Checkstyle:FinalParameters
java-style: final fields (private fields only)                   → ErrorProne:FieldCanBeFinal
java-style: switch over an enum names every case                 → ErrorProne:MissingCasesInEnumSwitch
java-style: a named method, not a lambda in a constant           → ErrorProne:UnnecessaryLambda
house: arrow switch, pattern instanceof, imports over FQNs       → ErrorProne:StatementSwitchToExpressionSwitch,
                                                                   PatternMatchingInstanceof, UnnecessarilyFullyQualified
house: no unused local or private method left after a change     → ErrorProne:UnusedVariable, UnusedMethod
house: @Override on every override                               → ErrorProne:MissingOverride
house: one mutability per returned collection; immutable enums   → ErrorProne:MixedMutabilityReturnType,
                                                                   ImmutableEnumChecker
house: catch only what can be thrown; keep the interrupt         → ErrorProne:CatchingUnchecked,
                                                                   InterruptedExceptionSwallowed
java-style: .toList(), not Collectors.toList()                   → ArchUnit:streamToListNotCollectors
java-style: cyclomatic complexity 5 or less                      → Checkstyle:CyclomaticComplexity (switch = 1)
java-style: lambda stays short                                   → Checkstyle:LambdaBodyLength (max 10 lines)
java-style: split a method that does two things                  → Checkstyle:MethodLength (max 150 lines)
java-style: formatter in the full gate                           → Spotless:palantirJavaFormat (spotlessCheck)
java-style: one blank line between members, no double blanks     → Checkstyle:EmptyLineSeparator (fields too)
java-style: never null to decide a case (optional block)         → NullAway:JSpecifyMode on @NullMarked packages
house: constructor injection, no @Inject/@Value/@Property field  → ArchUnit:constructorInjectionOnly (frozen)
house: no System.out/err, printStackTrace                        → ArchUnit:NO_CLASSES_SHOULD_ACCESS_STANDARD_STREAMS
house: no java.util.logging                                      → ArchUnit:noJavaUtilLogging
testing: AssertJ only, no JUnit Assertions or Hamcrest           → ArchUnit:assertjOnly
code/java: JSON as a text block, not an escaped one-line string → Checkstyle:jsonTextBlock
testing: one assertThat chain, never SoftAssertions              → ArchUnit:noSoftAssertions
testing: names should<Outcome>When<Trigger>                      → ArchUnit:testNamesSayOutcomeAndTrigger
testing: no // given // when // then comments                    → PMD:CommentContent
testing: arrange · act · assert blocks, one blank line apart,
         assertions only in the last block                       → TestLayoutTest (JavaParser, baseline file)
testing: no skipped tests                                        → ArchUnit:noDisabledTestMethods, noDisabledTestClasses
testing: Mockito only stubs and verifies; code under test calls  → ErrorProne:DirectInvocationOnMock
testing: tests that cannot fail                                  → pitest:SURVIVED on changed classes
                                                                   (mutation, maxSurviving = 0)
api: no unapproved breaking HTTP change                          → oasdiff:breaking (Ship scripts/api-diff.sh, exit 1)
api: spec matches code                                           → openapi:snapshot (checkOpenApiSnapshot)
events: body matches the committed contract                      → golden:event (<Event>ContractTest)
gradle: strict locks                                             → locking:STRICT (all configurations and the
                                                                   plugin classpath; *.lockfile)
gradle: no unused or undeclared dependency                       → dependency-analysis:buildHealth (in check)
gate: a branch never loosens a gate (suppression, baseline,
      config, deleted test)                                      → Ship scripts/gate-diff.py (exit 1)
```

Not enforced, review only: `final` on package-private and public fields, lambda parameters, a comment that restates
code, Javadoc outside seam interfaces, `stream().forEach` with a side effect, enums over strings, interfaces only at
seams, Mockito only at boundaries, `null` checks used as logic, `@EnabledIf` skips. `gate-diff.py` lists each new
comment line; the code reviewer judges it.

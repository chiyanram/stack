# Java guardrails

The base gate: Spotless, Checkstyle, PMD, Error Prone, NullAway, ArchUnit and TestLayoutTest, with optional JaCoCo coverage.

## Apply

1. Read the base package from the repo profile (for example `com.acme.orders`).
2. Merge `assets/base/gradle/libs.versions.toml.fragment` into `gradle/libs.versions.toml` (create it if missing). Where the repo already has an alias, keep one entry with the newer version and point the snippet at the repo's alias. Merge `assets/base/gradle.properties.fragment` into `gradle.properties` and `assets/base/settings.gradle.kts.snippet` into `settings.gradle.kts`, and move every `repositories { }` block out of the build files into settings.
3. Paste blocks 1 to 7 of `assets/base/build.gradle.kts.snippet` into `build.gradle.kts`, with the `import` line at the top. Keep the repo's own `useJUnitPlatform()`.
4. Paste block 8 (NullAway) only on a Micronaut 5 or JSpecify repo, and add `@NullMarked` to every `package-info.java` of main code. Paste block 13 (coverage) only when the repo's owner wants a coverage gate.
5. Copy `assets/base/config/` to `config/`. Copy `assets/base/src/test/resources/archunit.properties` to `src/test/resources/`; merge it if the file exists.
6. Copy both files in `assets/base/src/test/java/` to `src/test/java/<base package as path>/` without `.template`, and replace every `__BASE_PACKAGE__`.
7. If the repo's I/O package is not `io` or its public package is not `api`, change those names in `domainDoesNotDependOnIo` and `publicOnlyInApi`. When the profile's `stack:` line says `telemetry=host`, delete the rule `noJavaUtilLogging`: the Functions logger is a `java.util.logging.Logger`.
8. Run `./gradlew spotlessApply`. With `ratchetFrom` it formats only the files this MR changes; remove that line first when the repo is small enough to format whole.
9. Ratchet the old violations (below), prove each check (below), then `./gradlew check` must pass.
10. After the merge, profile the repo again so its `guardrails:` line names the tools.

## Ratchet: old violations pass, new ones fail

Record old violations once; clean each old pattern in its own backlog ticket. Never record a new violation.

When the list is too long to record, paste block 14 and set `quality.mode=warn` in `gradle.properties`: Spotless, Checkstyle, PMD, the compiler, Error Prone, NullAway and coverage then report and fail nothing, new violations included. ArchUnit and TestLayoutTest still fail, so do steps 2 and 5. `gate-diff.py` reports the switch, so the human accepts it. Delete the block and the property once the repo is clean.

1. **Spotless**: keep `ratchetFrom("origin/main")`. CI must fetch `origin/main`. Remove the line after a full `spotlessApply`.
2. **ArchUnit**: run `./gradlew test -PfreezeArchRules=true` once and commit `src/test/resources/archunit_store/`. A fixed violation leaves the store on the next local `test`; commit the smaller store. Record again only when you add a frozen rule or change its text.
3. **Checkstyle**: run `./gradlew checkstyleMain checkstyleTest --continue`, then write `config/checkstyle/suppressions.xml`, one `<suppress files="…\.java$" checks="<Check>"/>` per (file, check) pair in `build/reports/checkstyle/*.xml` (DTD `-//Checkstyle//DTD SuppressionFilter Configuration 1.2//EN`).
4. **PMD**: per failing legacy file, add `<exclude-pattern>.*/path/to/File\.java</exclude-pattern>` under `<description>` in `config/pmd/ruleset.xml`.
5. **TestLayoutTest**: run `./gradlew test --tests '*TestLayoutTest'`, then
   `grep -ohE '\.java: [A-Za-z0-9_.$]+ \(line' build/test-results/test/TEST-*.TestLayoutTest.xml | awk '{print $2}' | sort -u > src/test/resources/test-layout-baseline.txt` and commit it.
6. **Error Prone** and javac have no baseline: fix the legacy hits in this MR, or turn one check off with `disable("<Check>")` (`-<group>` in `-Xlint` for javac) and open a backlog ticket that turns it back on with its fixes.

## Prove each check in the repo

For each check you add or change: plant one violation in a new file, run the task, see it fail with the message, delete the file, run `./gradlew check` green. Never commit the planted file.

```
check          plant (new file)                                   task            fails with
Spotless       two methods with no blank line between them        spotlessCheck   The following files had format violations
Checkstyle     a parameter without final                          checkstyleMain  Parameter value should be final. [FinalParameters]
Checkstyle     a lambda parameter never read, not named _         checkstyleMain  [UnusedLambdaParameterShouldBeUnnamed]
PMD            every enum case listed, and a `default`            pmdMain         ExhaustiveSwitchHasDefault:
Error Prone    a local variable never read                        compileJava     warning: [UnusedVariable], then
                                                                                  error: warnings found and -Werror specified
Error Prone    a private field never reassigned, without final    compileJava     error: [FieldCanBeFinal]
NullAway       return null from a method in a @NullMarked package compileJava     error: [NullAway]
NullAway       a main package with no package-info.java           compileJava     error: [RequireExplicitNullMarking]
JaCoCo         a class with no test, below 80% of lines           check           lines covered ratio is
ArchUnit       System.out.println in a main class                 test            gets field <java.lang.System.out>
ArchUnit       a public class outside api (frozen rule)           test            has modifier PUBLIC
TestLayoutTest a test method with no blank line (one block)       test            1 block(s); want 2 or 3
Config cache   tasks.check { doLast { println(project.name) } }  check           invocation of 'Task.project' at execution time is unsupported
Settings repos repositories { mavenCentral() } in build.gradle.kts check           repository 'MavenRepo' was added by build file
```

## Gotchas

- `-PfreezeArchRules=true` sets `allowStoreCreation` and `refreeze`; `allowStoreUpdate=true` alone does not record a new violation of an existing rule.
- A missing ArchUnit store fails with `StoreInitializationFailedException`: `allowStoreCreation=false` stops a silent new store. Keep `allowStoreUpdate` at its default; with `false`, fixing a frozen violation fails.
- A frozen rule's store key is its text: a changed text needs one record run; check that it recorded only the old lines.
- ArchUnit reports a `$` class by the simple name `Definition`, so a `$` name filter silently freezes generated classes. The template's `GENERATED_BY_MICRONAUT` (synthetic or `@GeneratedSource`) skips them.
- `@MicronautTest` classes may keep `@Inject` fields: the field-injection rule skips them.
- `ratchetFrom` checks a changed legacy file whole, not only the changed lines.
- google-java-format adds the blank line between methods but not between fields; Checkstyle `EmptyLineSeparator` catches that, and legacy files `ratchetFrom` skips. Two constants need a blank line between them.
- `// spotless:off` and `// spotless:on` keep the hand layout of the code between them; the other tools still check it.
- A check that `-Werror` fails prints as `warning: [Check]`: read the warnings above `warnings found and -Werror specified`.
- `ExhaustiveSwitchHasDefault` fires only when every case is listed: a `default` that hides a missing case passes, so review looks for it.
- `allErrorsAsWarnings` does not lower a check that `error(…)` names; block 14 lowers those one by one, so it must stay last in the file.
- Error Prone skips a name that starts with `unused`, and Checkstyle `EmptyBlock` skips an empty `catch`: plant something else.
- Lambda branches count toward the enclosing method's cyclomatic complexity; a switch counts as one.
- Never enable Error Prone `Var` or `MissingDefault`, or Checkstyle `MissingSwitchDefault`: they demand the opposite of the house rules. `SystemOut` and `ThrowSpecificExceptions` stay off: ArchUnit covers both.
- `FieldCanBeFinal` checks private fields only, skips a private `@Inject` field, and ignores `@SuppressWarnings` for another check name.
- `MixedMutabilityReturnType` fires on `Collections.emptyList()` beside an `ArrayList`, not on `List.of()` beside one.
- `DirectInvocationOnMock` fails a test that calls the mock itself; pass the mock to the code under test.
- With Error Prone on, a colon `switch` with `default` stops at `compileJava` (`StatementSwitchToExpressionSwitch`) before PMD runs: plant a switch expression to prove PMD.
- Micronaut serde writes source under `build/generated/` without `@Generated`: block 7's `excludedPaths` keeps Error Prone off it.
- Micronaut 5 jars are Java 25 class files: `options.release = 21` cannot resolve them.
- TestLayoutTest checks `@Test`, `@ParameterizedTest` and `@RepeatedTest`; a lone `assertThatThrownBy(…)` needs an arrange block before it. A baseline line for a fixed, renamed or deleted method fails until you delete it.
- On JUnit 6 use `archunit-junit6` in place of `archunit-junit5` (not proven).

## Files

- `assets/base/build.gradle.kts.snippet`: blocks 1 to 8, 13 and 14; open at steps 3 and 4, and to ratchet with `quality.mode=warn`.
- `assets/base/gradle/libs.versions.toml.fragment`: the versions proven together; open at step 2.
- `assets/base/gradle.properties.fragment`, `assets/base/settings.gradle.kts.snippet`: Gradle's own gates (configuration cache, repositories only in settings) and build cache; open at step 2.
- `assets/base/config/`: Checkstyle and PMD configs; open at step 5, and to ratchet Checkstyle or PMD.
- `assets/base/src/`: `ArchitectureTest`, `TestLayoutTest` and `archunit.properties`; open at steps 5 and 6, or when a rule in them fails.

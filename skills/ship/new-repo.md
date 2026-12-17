# New repo

For a repo with no build file yet: its profile's `stack:` line says `unknown` for a tool the interview settled.

1. **Stack.** Record the settled values: `JOB set JOB_DIR stack='"java=25, micronaut=5.2.9"'`.
2. **Rules before the design.** The repo has no files to select rules from: pipe into `packs.py` the paths the design will create, with `printf`; write no file for them.
3. **Spec.** The repo starts with a skeleton ticket (build files, wrapper, an app that starts, one passing test), and a Default says how it is made (the framework's own generator, or by hand), marked `from <source>` or `assumed`.
4. **Build.** Slice 1 is built alone, with the instruction "Build slice 1 only". Then write the profile again, reading `WT` (the build file exists only on its branch), drop `STACK`, select the rules again, and spawn the builder for the rest.

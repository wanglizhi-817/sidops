# Contributing

Contributions should strengthen the identity evidence chain.

1. State the catalog lifecycle or serving failure, not only the model name.
2. Use public or synthetic vectors; never upload proprietary item content.
3. Add parity tests on a fixed mapping and migration snapshot.
4. Separate mapping metrics, frozen-generator metrics and online causal results.
5. Report code width, depth, catalog size, churn and collision policy.
6. Run `make test` and `sidops demo --out-dir /tmp/sidops-demo`.

Optional ML dependencies belong in adapters. The core audit and migration contract stays dependency-free.

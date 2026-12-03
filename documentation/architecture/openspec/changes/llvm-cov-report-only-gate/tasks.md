## 1. Shared tester

- [ ] 1.1 Add `llvm-tools-preview` to the test job toolchain components
- [ ] 1.2 Add install-llvm-cov, coverage (nextest driver, dev profile, same flags), and lcov-upload steps after the doctest steps in the test job
- [ ] 1.3 Extend the copiertv parity mapping with the new steps (job, command, guard triples)

## 2. Validation and review

- [ ] 2.1 Prove the leg on the fixture branch first (re-run `fixture/coverage-llvm-cov` against the changed tester via a caller pin — or replicate the steps), then run copiertv all variants + openspec strict green
- [ ] 2.2 Route the Tier-1 review packet after operator pre-review; no implementation until Tier-1, Tier-2 (if engaged), and operator signoff

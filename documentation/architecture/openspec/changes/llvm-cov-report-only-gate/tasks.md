## 1. Shared tester

- [x] 1.1 Add the separate dev-only toolchain-component step after the suite steps (required toolchain setup untouched)
- [x] 1.2 Add pinned install, coverage run (nextest driver, dev-only guard, exact gate flags, lockfile bootstrap, explicit timeout bound), report-validation step, and conditional lcov-upload steps (run condition on validation success, warn-and-omit otherwise), each coverage-only step soft-failing with visible diagnostics and its own timeout
- [x] 1.3 Extend the copiertv parity mapping with the new run triples; add upload-step assertions (action, path, name, conditions, order, soft failure); bump the config occurrence assertion to 3 (no-twin allowlist change rides in the MODIFIED delta)

## 2. Validation and review

- [x] 2.1 Exact-candidate evidence on fixture callers at the implementation tip — clean green (4 named per-cell lcovs, real hit/miss LCOV content inspected), empty (warn-and-omit, zero artifacts), red (gate failure red, coverage skipped), release exclusion, lockfile-less bootstrap; setup/run/upload/timeout failures each green with no artifact (v999 unresolvable-action fails loud at setup as the documented soft-fail boundary). Voided: pre-fixup and sha-mismatch runs.
- [x] 2.2 Run copiertv all variants + openspec strict green
- [ ] 2.3 Route the Tier-1 review packet after operator pre-review; no implementation until Tier-1, Tier-2 (if engaged), and operator signoff

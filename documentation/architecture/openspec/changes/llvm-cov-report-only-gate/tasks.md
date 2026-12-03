## 1. Shared tester

- [ ] 1.1 Add the separate dev-only toolchain-component step after the suite steps (required toolchain setup untouched)
- [ ] 1.2 Add pinned install, coverage run (nextest driver, dev-only guard, exact gate flags, lockfile bootstrap, explicit timeout bound), report-validation step, and conditional lcov-upload steps (run condition on validation success, warn-and-omit otherwise), each coverage-only step soft-failing with visible diagnostics and its own timeout
- [ ] 1.3 Extend the copiertv parity mapping with the new run triples; add upload-step assertions (action, path, name, conditions, order, soft failure); bump the config occurrence assertion to 3 (no-twin allowlist change rides in the MODIFIED delta)

## 2. Validation and review

- [ ] 2.1 Exact-candidate evidence on a fixture caller at the implementation tip, each failure exercised separately: setup failure, run failure, validate/omit path on empty output, upload failure, and timeout — all leave mandatory success intact; ordinary gate failure still red; valid named per-cell LCOV on the supported matrix only where the report is fresh and usable; lockfile-less render; release exclusion. (Prior fixture runs are preflight only.)
- [ ] 2.2 Run copiertv all variants + openspec strict green
- [ ] 2.3 Route the Tier-1 review packet after operator pre-review; no implementation until Tier-1, Tier-2 (if engaged), and operator signoff

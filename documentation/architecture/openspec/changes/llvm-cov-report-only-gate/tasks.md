## 1. Shared tester

- [x] 1.1 Add the separate dev-only toolchain-component step after the suite steps (required toolchain setup untouched)
- [x] 1.2 Add pinned install, coverage run (nextest driver, dev-only guard, exact gate flags, lockfile bootstrap, explicit timeout bound), report-validation step, and conditional lcov-upload steps (run condition on validation success, warn-and-omit otherwise), each coverage-only step soft-failing with visible diagnostics and its own timeout
- [x] 1.3 Extend the copiertv parity mapping with the new run triples; add upload-step assertions (action, path, name, conditions, order, soft failure); bump the config occurrence assertion to 3 (no-twin allowlist change rides in the MODIFIED delta)

## 2. Validation and review

- [ ] 2.1 Exact-candidate evidence on a fixture caller at the implementation tip (currently updated through the round-4 fixup): full-matrix green (6 cells incl. windows) with named per-cell LCOV artifacts and inspected content (SF/FNF/FNH/LH + zero STALE markers against seeded decoy) + final-gate green; empty suite warn-and-omit with zero artifacts + final-gate green; red suite fails exactly at the Test gate with coverage skipped + final-gate red; release profile skips all coverage steps; lockfile-less render bootstraps green; forced optional failure (bad flag / bad component / malformed-report / timeout) keeps the job green with final-gate green and no artifact; unresolvable action fails loud at setup (documented boundary). Record caller SHA + callee SHA per run. (Prior runs: pre-fixup and bogus-pin runs void; superseded green/empty/red runs recorded below for continuity.)
- [ ] 2.2 Run copiertv all variants + openspec strict green
- [x] 2.2 Run copiertv all variants + openspec strict green
- [ ] 2.3 Route the Tier-1 review packet after operator pre-review; no implementation until Tier-1, Tier-2 (if engaged), and operator signoff

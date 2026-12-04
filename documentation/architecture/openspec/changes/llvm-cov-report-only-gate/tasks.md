## 1. Shared tester

- [x] 1.1 Add the separate dev-only toolchain-component step after the suite steps (required toolchain setup untouched)
- [x] 1.2 Add pinned install, coverage run (nextest driver, dev-only guard, exact gate flags, lockfile bootstrap, explicit timeout bound), report-validation step, and conditional lcov-upload steps (run condition on validation success, warn-and-omit otherwise), each coverage-only step soft-failing with visible diagnostics and its own timeout
- [x] 1.3 Extend the copiertv parity mapping with the new run triples; add upload-step assertions (action, path, name, conditions, order, soft failure); bump the config occurrence assertion to 3 (no-twin allowlist change rides in the MODIFIED delta)

## 2. Validation and review

- [x] 2.1 Exact-candidate evidence (callers pin the shared SHA; all runs linked by head SHA below; candidate SHAs production-code-identical except noted):
  - Clean green full matrix on 512f15d: run 47328785095 (fixture 7586230) — all gates green + final-gate green; 5 named per-cell LCOVs (windows-arm64 omitted: coverage step fails soft there, job stays green); artifact content inspected (fresh SF path, FNF 2/3, LH 7/10, zero STALE-SEED markers despite seeded decoy).
  - Empty suite on 512f15d: run 47338266028 (fixture 5b839a5) — green + final-gate green, zero artifacts; validate skipped (no usable report), upload skipped.
  - Red suite on 512f15d: run 47328824602 (fixture 138c56d) — ordinary Test gate failure only, coverage steps skipped, final-gate red.
  - Release profile: all coverage steps skipped on every cell (dev-only guard).
  - Lockfile-less render: empty fixture carries no Cargo.lock; bootstrap generates it (runs green).
  - Failure controls, each with coverage steps soft-failing and job green, zero artifacts unless noted: bad component name with real logged toolchain error + 4 artifacts uploaded (run 47294723346 on fc-setup f174a35; run-level failure was an unrelated macos-intel lint setup death); bad llvm-cov flag with upload skipped (run 47298597113 on fc-run 9918a81); runtime upload 400 with log-verified CreateArtifact failure (run 47318342646 on fc-upload-retention 649fc79, superseding the v999 setup-failure runs); timeout pair on standalone probe branch fixture/timeout-semantics (run 47325960260 on c60f3c7: soft-timeout job green, hard-timeout job red, same trigger and runner pool).
  - Unresolvable action version fails loud at setup (jobs never start; fail-safe, out of soft-fail scope by design).
  - Superseded/void: pre-fixup runs, bogus-SHA pins, force-push-stale executions — none cited above.
- [x] 2.2 Run copiertv all variants + openspec strict green
- [ ] 2.3 Route the Tier-1 review packet after operator pre-review; no implementation until Tier-1, Tier-2 (if engaged), and operator signoff

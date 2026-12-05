## 1. Shared tester

- [x] 1.1 Add the separate dev-only toolchain-component step after the suite steps (required toolchain setup untouched)
- [x] 1.2 Add pinned install, coverage run (nextest driver, dev-only guard, exact gate flags, lockfile bootstrap, explicit timeout bound), report-validation step, and conditional lcov-upload steps (run condition on validation success, warn-and-omit otherwise), each coverage-only step soft-failing with visible diagnostics and its own timeout
- [x] 1.3 Extend the copiertv parity mapping with the new run triples; add upload-step assertions (action, path, name, conditions, order, soft failure); bump the config occurrence assertion to 3 (no-twin allowlist change rides in the MODIFIED delta)

## 2. Validation and review

- [x] 2.1 Exact-candidate evidence at callee 23fe4b1 (callers pin the SHA; prior pre-fixup and bogus-pin runs void):
  - Green full matrix: caller f4229ad, run 47352031864 — all 6 dev cells and all release gates green except release/build macos-arm64 infra-cancelled 3x (job never starts, zero steps; the delta adds no build-job steps; sibling macos-arm64 jobs green), so final-gate red solely from that (operator-accepted exception); 5 named per-cell LCOVs (windows-arm64 omitted: llvm-cov run fails soft there with no profile can be merged, platform toolchain limitation, job stays green); artifact inspected (565 B, SF + 10 DA, ends end_of_record with no trailing newline, FNF/FNH/LH present, zero STALE markers vs seeded decoy).
  - Tail-check decision: KEEP the strict check. The earlier CI validate failure was --summary-only stripping DA (73 B summary, no DA records), fixed by the full-record run in 23fe4b1; the CI artifact and the local repro both pass strict validation.
  - Empty suite: caller 029852a, run 47351990521 — green + final-gate green, zero artifacts (llvm-cov finds no profiles to merge on the empty suite and soft-fails; validate/upload skipped).
  - Red: caller 6efbfd3, run 47352112363 (after --failed rerun) — fails exactly at the Test (Dev) gate on the deliberate assertion, all llvm steps skipped, zero artifacts, final-gate red.
  - Release exclusion: zero llvm/coverage step groups in release job logs (run 47357690565 job 145127036487); lockfile-less: empty fixture carries no Cargo.lock and goes green via bootstrap; single-cell final-gate green: caller d680533, run 47357690565, artifact coverage-linux-arm64-dev.
  - Failure controls (FC-branch testers, behavior-identical leg): bad component run 47294723346; bad flag 47298597113; upload-400 run 47318342646; timeout pair run 47325960260 on c60f3c7 (soft green / hard red); unresolvable action fails loud at setup (documented boundary).
  - Local gates on the tip: copiertv default/maximum/executable-only green; openspec validate --all --strict 5/5 green.
- [x] 2.2 Run copiertv all variants + openspec strict green
- [ ] 2.3 Route the Tier-1 review packet after operator pre-review; no implementation until Tier-1, Tier-2 (if engaged), and operator signoff

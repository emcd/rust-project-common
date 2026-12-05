## 1. Shared tester

- [x] 1.1 Add the separate dev-only toolchain-component step after the suite steps (required toolchain setup untouched)
- [x] 1.2 Add pinned install, coverage run (nextest driver, dev-only guard, exact gate flags, lockfile bootstrap, explicit timeout bound), report-validation step, and conditional lcov-upload steps (run condition on validation success, warn-and-omit otherwise), each coverage-only step soft-failing with visible diagnostics and its own timeout
- [x] 1.3 Extend the copiertv parity mapping with the new run triples; add upload-step assertions (action, path, name, conditions, order, soft failure); bump the config occurrence assertion to 3 (no-twin allowlist change rides in the MODIFIED delta)

## 2. Validation and review

- [x] 2.1 Exact-candidate evidence (callers pin the callee SHA; prior pre-fixup and bogus-pin runs void):
  - Leg code tip fd4c300 (per-record validator + output-path clearing on top of 23fe4b1). Chain evidence at 23fe4b1 carries over (predecessor guards, gating, and upload conditions unchanged).
  - Green full matrix at 23fe4b1: caller f4229ad, run 47352031864 — all 6 dev cells and all release gates green except release/build macos-arm64 infra-cancelled 3x (never starts, zero steps; the delta adds no build-job steps; sibling macos-arm64 jobs green), so final-gate red solely from that (operator-accepted exception; record as mixed, not a full-green claim); 5 named per-cell LCOVs (windows-arm64 omitted: llvm-cov run fails soft there with no profile can be merged, platform toolchain limitation, job green); artifact inspected (565 B, SF + 10 DA, ends end_of_record with no trailing newline, FNF/FNH/LH present, zero STALE markers vs seeded decoy).
  - Corrected-validator happy path at fd4c300: caller 15fbd29, run 47470275886 — single-cell full green + final-gate green with artifact coverage-linux-arm64-dev through the per-record validator on a real CI report.
  - Guarded setup-failure control derived from the corrected workflow: callee 834cae9 (fd4c300 plus one typo'd component name), caller f7e94b5, run 47469513917 — real logged toolchain error (component unavailable, exit 1, soft-failed), install/run/validate/upload all skipped, zero artifacts, all gates green, final-gate green.
  - Empty suite at 23fe4b1: caller 029852a, run 47351990521 — green + final-gate green, zero artifacts (llvm-cov finds no profiles to merge and soft-fails; validate/upload skipped).
  - Red at 23fe4b1: caller 6efbfd3, run 47352112363 (after --failed rerun) — fails exactly at the Test (Dev) gate on the deliberate assertion, all llvm steps skipped, zero artifacts, final-gate red.
  - Release exclusion: zero llvm/coverage step groups in release job logs; lockfile-less: empty fixture carries no Cargo.lock and goes green via bootstrap.
  - Superseded and relabeled: old bad-component run 47294723346 and bad-flag run 47298597113 predate the outcome chain (the old component run uploaded artifacts) and cannot show the current failure behavior; upload-400 run 47318342646 is upload-infra evidence at its earlier scope (caller 11d02bd, callee 466971e); timeout pair run 47325960260 is standalone runner-semantics evidence (caller fixture/timeout-semantics c60f3c7); bogus-pin caller a5f89d8 run 47470242871 fails at setup resolution (void boundary).
  - Local gates on fd4c300: copiertv default/maximum/executable-only green (exact triples, five-step tail pin, malformed-pack execution of the workflow validator); openspec validate --all --strict 5/5 green.
- [x] 2.2 Run copiertv all variants + openspec strict green
- [x] 2.3 Route the Tier-1 review packet after operator pre-review; no implementation until Tier-1, Tier-2 (if engaged), and operator signoff

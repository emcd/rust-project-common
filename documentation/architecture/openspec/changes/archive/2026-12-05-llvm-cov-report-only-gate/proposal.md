## Why

The template has no coverage visibility: suites run green with no measure of what they execute, and the 2026-12-02 audit confirmed python-project-common has a coverage hook while we have none. A fixture prototype (branch `fixture/coverage-llvm-cov`, unmerged) proved `cargo-llvm-cov` works on our gates' toolchain and OS through both drivers, with exact discrimination on purpose-built dead code. Tier-1 round 1 (reviews/57) hardened the landing conditions: soft-failing coverage-only steps, minimal-feature semantics, and exact-candidate evidence before any threshold conversation.

## What Changes

- Shared tester test job gains a report-only coverage leg, dev profile only (guarded `inputs.cargo-profile == 'dev'`): a separate toolchain-component step (`rustup component add llvm-tools-preview`, timeout 5) placed AFTER the mandatory suite steps, leaving the required toolchain setup untouched; then pinned install (`cargo install cargo-llvm-cov --version 0.9.2 --locked`, timeout 10), coverage via the nextest driver with the gates' exact flags plus lockfile bootstrap into a fresh isolated path (`${{ runner.temp }}/coverage/lcov.info`, timeout 10); then a report-validation step gated on the coverage step's outcome that checks the fresh report is non-empty and well-formed LCOV (`test -s` plus `end_of_record` marker, timeout 1, warn-and-omit otherwise); then lcov upload via pinned `actions/upload-artifact@v7` (per-cell name, isolated path, timeout 5, `if-no-files-found: warn`, run condition requiring the validation step's successful outcome — warn and omit without a fresh usable report, including empty suites).
- Soft-fail by construction: each coverage-only step soft-fails (`continue-on-error`) with visible diagnostics, and each step after the first is gated on its predecessor's successful outcome — so a setup failure omits the whole leg (no artifact on failure) rather than running coverage on an unprepared toolchain. The leg shares the existing gates-dev → final-gate path and preserves its result through bounded soft-failure: isolation comes from soft-fail on every optional operation, not from needs-entry absence. Doctests are explicitly out of scope (minimal-feature nextest coverage only).
- No threshold: the leg produces visibility, not verdicts, and MUST NOT enforce any threshold. Empty suites keep `--no-tests=warn` semantics (warn-and-pass, no numeric floor promised).
- `quality-gates` spec gains one MODIFIED requirement pinning the above (driver, profile guard, soft-fail, artifact, no-threshold rule, doctest exclusion).
- Copiertv parity updated: new run triples in the expected mapping; explicit upload-step assertions (action, path, name, conditions, order, soft failure); config occurrence assertion 2→3. The hook no-twin contract change rides in the MODIFIED spec delta (allowlist extension), not in tasks.

## Capabilities

### New Capabilities

- None (extends the existing shared-tester contract, not a new capability).

### Modified Capabilities

- `quality-gates`: one MODIFIED requirement for the report-only coverage leg (new guard, soft-fail, timeout bounds, conditional artifact, and no-threshold rule in the shared tester).

## Impact

- `.github/workflows/xrepo--tester.yaml` (test-job leg), `openspec/specs/quality-gates/spec.md` (one requirement + scenarios), `.auxiliary/configuration/copiertv/general.toml` (parity mapping + upload assertions + occurrence count).
- Consumers: no action; per-cell lcov artifacts appear on dev runs where the coverage run succeeds with a fresh usable report (best effort — warned-and-omitted otherwise). No rendering changes (shared file, not template output).
- Cost: uncached installs measured on the fixture (~45s llvm-cov; nextest already installed in the job). Release profile untouched.

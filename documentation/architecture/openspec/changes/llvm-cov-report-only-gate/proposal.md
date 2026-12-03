## Why

The template has no coverage visibility: suites run green with no measure of what they execute, and the 2026-12-02 audit confirmed python-project-common has a coverage hook while we have none. A fixture prototype (branch `fixture/coverage-llvm-cov`, unmerged) proved `cargo-llvm-cov` works on our gates' toolchain and OS, through both plain-cargo and nextest drivers, with exact discrimination on purpose-built dead code (69.23% regions). Time to wire the report leg into the shared tester — report-only first, thresholds only after a fleet baseline exists.

## What Changes

- Shared tester gains a report-only coverage leg inside the existing test job (reusing its toolchain, nextest install, and lockfile bootstrap): dev profile, full platform matrix (same cells as the gates), `cargo llvm-cov` via the nextest driver (proven compatible with our `--no-default-features` + config-file invocation), `llvm-tools-preview` added to the job's toolchain components, lcov uploaded as a per-cell artifact. No `fail-under` threshold: the leg always passes; it produces visibility, not a verdict.
- `quality-gates` spec gains one requirement pinning the report-only leg (driver, profile, artifact, no-threshold rule).
- Copiertv parity checks gain the new steps in the expected mapping (same treatment as every other shared gate step).
- No threshold, no badge, no consumer action required. Custom gates and local hooks untouched.

## Capabilities

### New Capabilities

- None (extends the existing shared-tester contract, not a new capability).

### Modified Capabilities

- `quality-gates`: one ADDED requirement for the report-only coverage leg (new behavior in the shared tester).

## Impact

- `.github/workflows/xrepo--tester.yaml` (new leg), `openspec/specs/quality-gates/spec.md` (one requirement + scenarios), `.auxiliary/configuration/copiertv/general.toml` (parity mapping).
- Consumers: no action; coverage artifacts appear on their runs. No rendering changes (shared file, not template output).
- Cost: ~3 uncached install minutes per cell on first runs (toolchain component + llvm-cov + nextest already installed in test jobs — the leg reuses the test job's installs by living in the same job).

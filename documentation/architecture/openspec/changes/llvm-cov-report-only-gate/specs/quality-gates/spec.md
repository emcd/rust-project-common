## ADDED Requirements

### Requirement: Shared tester emits report-only coverage

The shared tester test job MUST run a report-only coverage leg after the suite steps: dev profile, `cargo llvm-cov` via the nextest driver with the same `--no-default-features`, `--locked`, and `--config-file` invocation as the gates, `llvm-tools-preview` on the job toolchain, lockfile bootstrap per gate convention. The leg MUST upload the lcov report as a per-cell artifact. The leg MUST NOT enforce any threshold: it always passes and changes no gate verdict.

#### Scenario: Suite runs with coverage
- **WHEN** the shared tester runs the dev-profile suite on any cell
- **THEN** an lcov artifact is uploaded for that cell alongside the passing gates

#### Scenario: Empty suite still passes
- **WHEN** a crate has no tests yet
- **THEN** the coverage leg passes (possibly 0%) exactly as the zero-test-tolerant gates do

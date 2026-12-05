## Context

The shared tester (`xrepo--tester.yaml`) runs lint/build/test per cell across dev and release profiles. Coverage was never wired. The fixture prototype de-risked the tooling; Tier-1 round 1 converted the landing into hardened conditions (soft-fail, minimal-feature semantics, exact evidence). This design records those answers.

## Goals / Non-Goals

**Goals:**

- Every shared-tester dev run attempts a per-cell lcov artifact from the minimal-feature suite, best effort, giving the fleet its first coverage baseline; runs without a fresh usable report warn and omit instead.
- Zero new failure modes: every coverage-only step carries an explicit timeout and soft-fails with visible diagnostics, and the leg shares the gates-dev path while preserving its result; no `needs` changes, no verdict changes.

**Non-Goals:**

- No thresholds, badges, or merge-blocking (follow-up change once the baseline exists). The delta states the no-threshold rule explicitly.
- No release-profile coverage (optimized builds distort source mapping; dev only).
- No consumer-side changes: shared file only, nothing rendered.

## Decisions

- **Same test job, not a new job** (over a standalone coverage job). Reuses the toolchain setup, the nextest install, and the lockfile bootstrap already paid for in that job.
- **Nextest driver over plain cargo test** (both proven on the fixture). Coverage must observe the runner the fleet ships suites through.
- **Separate component step after the suite, required toolchain setup untouched** (over extending the setup step). The toolchain install is a required gate dependency; coverage must not touch it. A standalone `rustup component add` step placed after the mandatory suite steps keeps the blast radius obvious and separately breakable in evidence runs.
- **Soft-fail via `continue-on-error` on every coverage-only step** (over failing the job). This is the actual isolation mechanism: the leg shares the gates-dev job result, and gates-dev feeds final-gate, so needs-entry absence alone isolates nothing. Each step after the first is additionally gated on its predecessor's successful outcome, so a setup failure omits the whole leg instead of running coverage on an unprepared toolchain. A coverage step failing must be visible in the log but must not touch the job result; the upload additionally requires the validation step's successful outcome and warns-and-omits without a fresh, complete, meaningful report.
- **Explicit `timeout-minutes` on every coverage-only step (component 5, install 10, run 10, validate 1, upload 5)** (over unbounded execution). Bounds each optional operation; the timeout path itself is evidence-tested (short-timeout sleeper stays green).
- **Dev profile only, doctests excluded.** Minimal-feature nextest coverage is the defined quantity; default-feature doctests are a different configuration and stay out of this leg.
- **No local twin by design.** Coverage instrumentation is too slow for commit hooks, so the hook no-twin contract carries the narrow coverage-only allowlist extension (in the MODIFIED spec delta, not here); the leg is verified by upload/behavior assertions instead of command-twin mapping.

## Risks / Trade-offs

- [Risk] Soft-fail lets a persistently broken leg go unnoticed → Mitigation: visible diagnostics per run plus the artifact-presence signal; threshold follow-up converts signal to verdict once the baseline exists.
- [Risk] Instrumented compile adds wall time to the test job → Mitigation: dev-only, same-job reuse; measured seconds on the fixture beyond installs already paid.
- [Risk] Per-cell artifacts without aggregation are hard to read fleet-wide → Mitigation: accepted; aggregation is a follow-up decision, and per-cell is the correct first granularity for matrix honesty.

## Migration Plan

Shared file change: no consumer migration. Roll out by moving the float after fixture evidence per the promotion rule (exact-candidate controls below, then normal promotion checks; fixture replication alone is preflight, not promotion evidence).

## Open Questions

- None for this change. Deferred: threshold value, badge, aggregation (follow-up after baseline).

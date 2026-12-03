## Context

The shared tester (`xrepo--tester.yaml`) runs lint/build/test per cell across dev and release profiles. Coverage was never wired: the audit gap is real, and the fixture prototype de-risked the tooling (both drivers green, exact discrimination, known failure mode fixed with the standard lockfile bootstrap). Report-only first is the conservative landing: thresholds without a baseline become decoration or noise.

## Goals / Non-Goals

**Goals:**

- Every shared-tester run emits a per-cell lcov artifact from the dev-profile suite, giving the fleet its first coverage baseline.
- Zero new failure modes: the leg cannot red a run (no threshold), needs no consumer action, and changes no gate verdicts.

**Non-Goals:**

- No thresholds, badges, or merge-blocking (follow-up change once the baseline exists).
- No release-profile coverage (optimized builds distort source mapping; dev only).
- No consumer-side changes: shared file only, nothing rendered.

## Decisions

- **Same test job, not a new job** (over a standalone coverage job). Reuses the toolchain setup (plus one component), the nextest install, and the lockfile bootstrap already paid for in that job; a new job would duplicate ~3 uncached minutes per cell for identical environment. Rejected alternative: separate job with its own matrix — cleaner isolation, unjustified cost.
- **Nextest driver (`cargo llvm-cov nextest`) over plain `cargo llvm-cov test`** (both proven on the fixture). The fleet runs suites through nextest; coverage must observe the same runner, or the numbers describe a configuration nobody ships.
- **Dev profile only.** Release optimization confuses region mapping and doubles instrumented-compile cost; dev is the suite developers iterate on.
- **Per-cell lcov artifact, log summary.** No aggregation across the matrix in this change (follow-up once baseline shows whether aggregation is wanted).

## Risks / Trade-offs

- [Risk] Instrumented compile adds wall time to the test job → Mitigation: dev-only, same-job reuse; measured seconds on the fixture beyond installs already paid.
- [Risk] Report-only artifacts get ignored and rot → Mitigation: explicitly scoped as baseline-gathering with a threshold follow-up named in tasks; the artifact's existence is the deliverable, not its review.
- [Risk] llvm-tools-preview component drift across toolchain updates → Mitigation: pinned toolchain channel (1.98) already governs the job; component rides the same pin.

## Migration Plan

Shared file change: no consumer migration. Roll out by moving the float after fixture evidence per the promotion rule (fixtures stay green; coverage leg verified on the fixture branch first).

## Open Questions

- None for this change. Deferred: threshold value + badge/aggregation (follow-up after baseline).

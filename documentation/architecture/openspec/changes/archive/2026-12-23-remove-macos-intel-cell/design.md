## Context

The initializer emits the cartesian product of the OS and CPU answers.
Default answers (Linux+macOS, both CPUs) emit four cells including
macos/x86_64 on `macos-26-intel` runners (target
`x86_64-apple-darwin`); answers also selecting Windows emit six. The shared tester validates that cells are
a nonempty subset of its pinned tuple allowlist, and the releaser consumes
the same initializer output for its binary matrix. The Intel pool's queue
contention now stalls final-gate fleet-wide — every cell is required, so
one un-acquired Intel runner blocks QA and releases behind it — and Intel
macOS is terminal: macOS 26 is the last release for Intel Macs and no
newer Intel runner images exist.

Fleet disposition (Tier-2 advisory record `home:reviews/67`, Dec 2026):
drop required QA and default native Intel jobs, keep ARM macOS required,
no translated-testing bridge, Intel binaries only where a cross-build is
demonstrated per artifact. Sequencing is verified against the pinned
tester revision (`gha-1`/`gha-1.1` peel to `67ba3cb9…`): validation is
subset-based, so ceasing emission while retaining the accepted tuple is
`gha-1`-compatible with no tester major or lockstep for this step.

Promised-asset inventory before cutover: executable publishers' GitHub
releases publish the raw per-target binary (`{{crate_name}}-<target>`,
e.g. `<crate_name>-x86_64-apple-darwin`, no tarball) from the releaser's
per-cell build matrix, a generated `SHA256SUMS.txt` over the uploaded
artifacts, and a Sigstore provenance bundle attesting the sums file and
binaries. Under the default exclusions, dropping the cell removes that
raw Intel binary, its checksum line, and its attestation subject from the
first consumer release after update; the bundle remains for the other
assets. Library-only publishers
ship no binary asset and lose nothing. crates.io publication (source
package) and documentation assets are unaffected.

## Goals / Non-Goals

**Goals:**

- By default no rendered project requires an Intel macOS runner for QA or
  release; final-gate no longer waits on the Intel pool. (Explicit
  `platform_exclusions` overrides are consumer choices outside the fleet
  default policy.)
- Existing consumers on the old initializer keep validating against the
  unchanged shared tester (`gha-1` compatible, no lockstep migration).
- Selections that would silently lose a selected OS's last cell fail
  loudly with migration guidance instead of degrading coverage quietly.

**Non-Goals:**

- No Rosetta/translated test cell and no native Intel job in any default.
- No shared-tester allowlist removal in this change; retiring the legacy
  tuple is a separately promoted major when a future change chooses it.
- No publish-only Intel cross-build as a template default. Retaining an
  Intel artifact through a publish-only cross-build requires a per-project
  demonstration (below), decoupled from QA; this change does not build that
  path. The criteria do not apply to a native Intel override
  (`platform_exclusions: []`), which runs QA on Intel runners.

## Decisions

- **Generic exclusions, retained tuple.** A new `platform_exclusions`
  answer (multiselect over the six `os:cpu` pairs, default
  `[macos:x86_64]`) drives the initializer's emission filter generically —
  no pair-specific logic anywhere. The runner/target tables and the
  tester's allowlist stay byte-unchanged, so setting the list to `[]` opts
  a project back into native Intel QA and binary builds on the unchanged
  tester. Filtering once at emission is the single point of control: the
  tester and releaser jobs consume initializer output through a platform
  axis (`matrix.platform` from the initializer JSON), so every consumer
  sees identical filtered outputs with no tester change, and answers are
  project-owned so the choice survives template updates. Copiertv's mapping agreement is already
  subset-based (rendered cells within the allowlist), so no validation
  semantics change — only the emitted sets shrink (four to three for the
  Linux+macOS answers, six to five where Windows is also selected).
  Old-six consumers are unaffected because neither their
  initializer nor the tester changes under them.
- **Reject cell-losing selections loudly.** After filtering, the rendered
  initializer fails visibly with guidance whenever a selected operating
  system would emit no cells (select another CPU for that OS, or remove
  the exclusion / drop the OS) — including mixed selections where other
  cells (e.g. Linux x86_64) remain, so the guard keys on per-OS coverage,
  not on total emptiness. An empty emitted platform list likewise fails in
  the initializer instead of passing silently to tester validation. Linux
  and Windows x86_64 selection is preserved exactly under the default
  exclusions (explicit exclusions can remove any pair, subject to the
  per-OS rejection above), and mandatory gates apply to the emitted pairs
  as before.
- **Announce in the runbook, inventory first.** The consumer guide carries
  the drop announcement with support status (assets published by releases
  before this change remain as published; no new Intel assets after
  update under default exclusions) and the publisher consequence, so the
  notice lands with the implementation and ahead of the first template
  release carrying it. The announcement scopes its cutoff promises to the
  defaults and documents override semantics: the exclusions list replaces
  the default wholesale (restate `macos:x86_64` when adding another
  exclusion to keep Intel dropped), `[]` restores Intel QA and binaries,
  and every excluded pair loses its binary asset on the next release.
- **Publish-only retention is demonstrated, per project.** A consumer
  keeping an Intel artifact through a publish-only cross-build — rather
  than the native `[]` override, which runs QA — must show an owner, a
  demonstrated
  target build including native dependencies, architecture/linkage and
  packaging checks, the normal integrity gates (checksums, provenance),
  an explicit "Intel runtime untested" label, and a review date. Pure-Rust
  cross-compilation alone does not qualify a template default.

## Risks / Trade-offs

- ARM-pool contention remains; removing the Intel cell deletes one
  blocking dependency but promises no fleet queue relief.
- Under default exclusions publishers lose the Intel binary asset on their
  next release after update (any excluded pair loses its binary the same
  way; `[]` restores Intel QA and binaries with the contention back on the
  project). The announcement and the last-Intel status statement are the
  mitigation; blocked publishers announce an immediate cutoff rather than
  holding releases for another Intel run.
- Retaining the legacy tuple indefinitely is a deliberate compatibility
  posture: the allowlist becomes a superset of what current initializers
  emit until a separately promoted major retires it.

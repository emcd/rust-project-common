## Why

The macOS x86_64 matrix cell runs on scarce Intel runners whose queue
contention now stalls the whole final-gate across the fleet: one
un-acquired cell blocks every QA and release run behind it. Intel macOS is
a terminal platform (macOS 26 is the last Intel-macOS release and no newer
Intel runner images exist), and translated testing on ARM runners would
mask exactly the architecture-specific behavior the cell exists to catch.
The fleet disposition is to drop required native Intel jobs, keep ARM
macOS required, and retain Intel binaries only where a cross-build is
demonstrated — announced now in the consumer runbook so publishers can
plan their last Intel releases deliberately.

## What Changes

- Platform exclusions become an explicit template answer
  (`platform_exclusions`, default `[macos:x86_64]`): the initializer emits
  the cartesian product minus excluded pairs, so macOS cells are arm64-only
  by default while Linux/Windows x86_64 cells are untouched. Setting
  `platform_exclusions` to `[]` explicitly restores native Intel QA and
  binary builds in full; the list replaces the default wholesale, so
  adding another exclusion requires restating `macos:x86_64` to keep Intel
  dropped, and any excluded pair loses its binary asset the same way.
  Per-answer emitted sets
  shrink from four cells to three for the default/executable-only answers
  (Linux+macOS) and from six to five where Windows is also selected.
- Selections that would silently lose a selected operating system's last
  cell (for example macOS selected with x86_64 only under the default
  exclusions) fail visibly in the initializer with migration guidance, as
  does any selection emitting zero platforms. Default selections are
  unaffected beyond losing the Intel cell.
- The shared tester is unchanged: its allowlist keeps the legacy
  macos/x86_64 tuple, so `gha-1` consumers on the old initializer keep
  validating and no tester major or lockstep is required for this step.
- Releaser consequence (same initializer output): under default
  exclusions, executable publishers' consumer GitHub releases stop
  carrying the raw `<crate_name>-x86_64-apple-darwin` binary, its
  `SHA256SUMS.txt` line, and its share of the provenance attestation
  subjects from the first release after update (the provenance bundle
  remains for the other assets; `[]` restores the Intel binary as well as
  the QA cell). crates.io publication is unaffected.
  Publish-only Intel retention is not a template default; it requires the
  demonstrated-build criteria in the design as an explicit per-project path.
- The consumer runbook announces the drop with migration guidance and the
  support status of already-published Intel assets.

## Capabilities

### New Capabilities

- None.

### Modified Capabilities

- `quality-gates`: the selected-pairs requirement makes matrix exclusions
  (default macos/x86_64) a first-class answer, requires loud initializer
  rejection for selections losing a selected OS's last cell (or emitting
  nothing), and records that the shared tester retains the legacy tuple
  under `gha-1` compatibility.

## Impact

- Affected template files: `template/.github/workflows/common-initializer.yaml.jinja`
  (generic exclusion filter and coverage rejection), `copier.yaml` (new
  `platform_exclusions` answer), consumer guide
  `documentation/applying-template-updates.md` (announcement and migration).
- Validation: `.auxiliary/configuration/copiertv/general.toml` matrix
  assertions (default cell set loses macos/x86_64; mapping agreement stays
  subset-based against the unchanged tester allowlist).
- No shared tester change, no `gha` tag action, and no releaser template
  change (it consumes initializer output as today). Consumers receive the
  change on their next template update; under default exclusions their
  next tagged release is the first without an Intel-macOS binary asset, as
  announced, while an explicit `[]` override restores it with the
  contention consequences on the project.

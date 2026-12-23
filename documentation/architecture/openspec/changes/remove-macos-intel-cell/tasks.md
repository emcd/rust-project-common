## 1. Initializer emission

- [ ] 1.1 Add the `platform_exclusions` question to `copier.yaml` (multiselect over `os:cpu` pairs, default `[macos:x86_64]`) and carry it in the copiertv answer fixtures; filter emission generically in `template/.github/workflows/common-initializer.yaml.jinja` (tables and shared-tester allowlist untouched)
- [ ] 1.2 Fail visibly in the initializer with migration guidance when any selected operating system would emit no cells or when no platform would be emitted

## 2. Validation pins

- [ ] 2.1 Update copiertv matrix assertions with exact per-answer sets under the default exclusions carried by the fixtures: default/executable-only emit 3 cells (linux x86_64, linux arm64, macos arm64), maximum/catalog/custom-owner emit 5 (those plus windows x86_64 and windows arm64); no macos/x86_64 in these default-exclusion fixtures; mapping agreement still subset-based against the unchanged tester allowlist
- [ ] 2.2 Scratch-check initializer emission cases: default selection emits its exact 3-cell set; maximum selection emits its exact 5-cell set; mixed linux+macos with x86_64 only (default exclusions) is rejected with guidance despite a nonempty Linux remainder; empty selection is rejected; windows x86_64-only without macOS emits its single valid cell; a non-macOS exclusion (`windows:arm64`, with `macos:x86_64` restated) retains the windows x86_64 cell; excluding both linux pairs is rejected while macOS cells survive; real Copier default applies `[macos:x86_64]` when pre-change saved answers lack the key; explicit `[]` and custom lists round-trip through saved answers and update (emission follows the saved list)

## 3. Document the drop

- [ ] 3.1 Add the runbook announcement and migration guidance to `documentation/applying-template-updates.md`: cell removed under the fleet default policy, last-Intel status guidance scoped to defaults (affected publishers identify their last Intel-carrying tag/download and state its support status; already-published releases keep their assets and download links; no new Intel assets after update), arm64/drop-macos guidance, override semantics (`[]` restores Intel QA and binaries; the list replaces wholesale so adding an exclusion requires restating `macos:x86_64`; any excluded pair loses its binary), publisher consequence scoped to executable publishers (raw `<crate_name>-x86_64-apple-darwin` binary, its checksum line, and its provenance subject disappear; bundle remains), and the demonstrated-build criteria for any Intel artifact retained through a publish-only cross-build (not applicable to the native `[]` override, which runs QA)

## 4. Validate

- [ ] 4.1 Run copiertv for all five variants and `openspec validate --all --strict`
- [ ] 4.2 Feed the old six-cell set and each new per-answer set (3 and 5 cells) through the unchanged pinned tester validation step from the `gha-1` revision, recording acceptance semantics distinctly from hosted execution (repo validate-template CI runs copiertv, not hosted platform jobs, and is not cited as platform evidence)

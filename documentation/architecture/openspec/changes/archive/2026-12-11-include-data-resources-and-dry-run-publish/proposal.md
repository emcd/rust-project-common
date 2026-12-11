## Why

Doxite embeds per-crate templates from a top-level `data/` directory with `include_str!`, and the template's `package.include` has no `data` glob. Today that gap is silent: the releaser package job runs `cargo package --locked --no-verify`, so a crate missing its resources packages cleanly and fails only at `cargo publish` time — or ships broken if verification is ever skipped again. The fix closes both halves: ship `data/` in the published crate, and verify the packaged crate builds before any publisher runs.

## What Changes

- `template/Cargo.toml.jinja`: add `data/**` to both `include` lists (workspace-inherited and standalone), mirroring the existing entries.
- `template/.github/workflows/releaser.yaml.jinja`: drop `--no-verify` from the package step so the job builds the packaged crate; missing resources fail the package job instead of reaching publish.
- Spec deltas only (cargo-manifest ADDED requirement for published data resources; quality-gates package-job verification sentence plus scenario). No new Copier questions, no new hooks, no gate-structure changes.

## Capabilities

### New Capabilities

- None.

### Modified Capabilities

- `cargo-manifest`: one ADDED requirement pinning published data resources and the `data/` compile-time-resources convention.
- `quality-gates`: package-job verification sentence plus scenario (packaged crate must build before publishers run). No gate-structure changes.

## Impact

- `template/Cargo.toml.jinja`, `template/.github/workflows/releaser.yaml.jinja`, two spec deltas.
- Consumers with a top-level `data/` directory get it packaged automatically on next render; the release package job grows one verification build per platform, catching missing resources before any publisher runs.
- No gate-structure, hook, input, or versioning changes.

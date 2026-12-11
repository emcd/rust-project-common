## Context

`template/Cargo.toml.jinja` scopes `package.include` to `src/**`, `Cargo.toml`, `Cargo.lock`, `CHANGELOG.md`, `README.md`, `LICENSE.txt`, and `documentation/**`. Consumers embedding compile-time resources (doxite's `data/` templates via `include_str!`) fall outside that list. The releaser's package job (`template/.github/workflows/releaser.yaml.jinja`) runs `cargo package --locked --no-verify`, which skips the packaged-crate build — the one step that would catch the omission — so the failure surfaces only at `cargo publish` time. No spec pins either the include list or package-job verification, and no copiertv check asserts the package command.

## Goals / Non-Goals

**Goals:**

- Ship top-level `data/` in published crates by default so `include_str!` resources are present at build time.
- Fail missing resources in the package job, before any publisher runs, with no consumer-specific knowledge in the template.
- Pin both behaviors in the specs so the contract survives.

**Non-Goals:**

- No new Copier questions, hooks, jobs, inputs, or versioning. The package job keeps its shape, triggers, and permissions; only the bypass flag goes.
- No per-consumer resource registry or manifest auditing. The template cannot know which data files a consumer needs; building the packaged crate is the generic check.
- No changes to the shared xrepo tester, publishers, or attestation flow.

## Decisions

- **Drop `--no-verify` from the package step** (rather than adding a separate `cargo publish --dry-run` step). The package job's stated purpose is that publishers never run on unpackaged gates; building the packaged crate is that verification, in the existing step, with no new auth or network questions. Dry-run was considered and rejected: it re-packages for no additional signal beyond what the verify build already gives.
- **`data/**` alongside the existing globs, in both include lists** (workspace-inherited and standalone), rather than a consumer-extensible include answer. A new question would ask every consumer about a need most do not have; the glob is harmless when `data/` is absent (cargo ignores non-matching globs).
- **`data/` documented as the compile-time-resources convention in the spec requirement**, not a separate guide section. The spec is the contract; the guide changes only if consumers ask for worked examples.

## Risks / Trade-offs

- [Risk] Release package jobs pay one verification build per platform → Mitigation: accepted; release runs are infrequent (tags or manual dispatch), and the build is the check that was missing. It resolves locked dependencies from the registry like any build; no new network beyond that.
- [Risk] A consumer with a large `data/` directory slows packaging and bloats the crate → Mitigation: same trade-off as `src/**` today; consumers keep generated artifacts out of `data/` by the same discipline that keeps them out of `src/`. Normal Cargo exclusions apply (a nested `Cargo.toml` subtree is omitted), and explicit `include` can collect git-ignored assets, so consumers inspect `cargo package --list` output; edited manifests and workflows reconcile per the apply guide.
- [Risk] `--no-verify` was load-bearing for some slow-network/slow-runner case → Mitigation: the verify build compiles the packaged crate from a normalized manifest in the package job, which specifies no shared cache with the build job; versioned path dependencies resolve from the registry and workspace patches are stripped, so verification can need fetches the checkout build did not (or an already-published dependency). That trade-off is accepted for pre-publish assurance. The build is a normal packaged build, not an every-feature/target matrix.

## Migration Plan

Template-only change. Unmodified consumers pick it up on next render/update with no new answers or setup: `data/` ships automatically, and the next release package job verifies the build. Edited manifests and workflows reconcile per the apply guide; review the archived change before updating. Revertible by revert.

## Open Questions

- None. Implementation waits for Tier-1 proposal approval and operator signoff.

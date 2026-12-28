## Why

Downstream crates with native or non-Rust build prerequisites (Zig,
CMake, protobuf, Xcode pinning) must currently edit the template-owned
tester and releaser workflows to provision them, so every template
update replays those edits as merge conflicts in files the template
owns. A presence-guarded, consumer-owned setup action lets such
projects provision their environment with zero template-workflow
diffs, while projects without native prerequisites skip setup entirely
(releaser staging still applies to every publisher).

## What Changes

- After every `Set Up Toolchain` step in the shared tester jobs
  (lint/build/test), the rendered tester documentation job (when
  documentation is enabled), and the rendered releaser jobs that set
  up a toolchain (package, build-docs, build-binaries), a
  `Set Up Build Environment` step runs the consumer-owned local
  composite action `./.github/actions/setup-build-env` — only when
  that action file exists in the checked-out consumer tree
  (`hashFiles` guard). No new copier answer.
- Publisher boundary restructured Python-style: the package job
  preserves whole-matrix verification and uploads each cell's packaged
  crate under a unique per-cell name alongside the actual workspace
  lockfile it used (committed preserved and anchoring, generated
  staged and accepted as producer authority over resolution); the
  credentialed `publish-crates-io` job downloads only
  the deterministic producer's staged crate and workspace lockfile
  (first emitted platform) into isolation outside the checkout, fails
  closed on missing/ambiguous/mismatched inputs, verifies equivalence
  like-for-like (workspace lockfile to workspace lockfile, `--no-verify`
  repackage matching the staged crate file-for-file including its
  packaged lockfile), and only then republishes from the checked-out
  tag source with `cargo publish --locked --no-verify` — no consumer
  setup or build-verification code runs there, for any consumer, with
  or without a setup action. Cargo has no publish-from-`.crate` mode,
  so the staged crate is the verification anchor rather than the
  uploaded bytes.
- The action file itself is consumer-owned: the template never
  renders, updates, or deletes `.github/actions/setup-build-env/`.
  A missing file skips setup entirely (releaser staging still applies
  to every publisher); a failing setup action fails the job visibly.
- The shared tester gains an immutable `@gha-X.Y` promotion for this
  change (fixture evidence first, float move operator-gated as
  usual); the rendered releaser carries the same guarded step in
  template updates.
- The consumer guide documents the convention, placement, and
  consumer responsibilities (composite action portability across
  the matrix OSes).

## Capabilities

### New Capabilities

- None.

### Modified Capabilities

- `quality-gates`: a new requirement defines the optional
  consumer-owned build-environment setup hook — presence-guarded
  invocation after toolchain setup in the tester and releaser jobs,
  visible failure, and template non-ownership of the action file —
  plus the staged publish boundary (deterministic producer crate,
  equivalence verification, `--no-verify` publish executing no
  consumer setup or build-verification code in the credentialed job,
  subject to trusted-tag/Cargo-configuration assumptions) applying to
  every consumer.

## Impact

- Affected files: `.github/workflows/xrepo--tester.yaml` (shared
  tester, three jobs), `template/.github/workflows/tester.yaml.jinja`
  (documentation job), `template/.github/workflows/releaser.yaml.jinja`
  (guarded sites plus publish staging), `.auxiliary/configuration/copiertv/general.toml`
  (step presence/condition/ordering and publish-staging pins), consumer guide.
- No new copier answer. Projects without the action file skip setup
  entirely, though releaser staging (per-cell uploads, staged publish)
  applies to every publisher regardless. Projects with native
  prerequisites gain a stable, update-proof
  injection point; their action runs with the jobs' existing
  `contents: read` permissions, like consumer custom-gate code today.

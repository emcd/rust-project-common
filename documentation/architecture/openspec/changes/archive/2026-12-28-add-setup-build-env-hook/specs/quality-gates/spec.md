## ADDED Requirements

### Requirement: Consumer build-environment setup hook

The shared tester lint, build, and test jobs, the rendered tester documentation job when documentation is enabled, and the rendered releaser package, build-docs, and build-binaries jobs MUST run a consumer-owned build-environment setup action when the consumer provides one: immediately after `Set Up Toolchain`, a step MUST invoke `./.github/actions/setup-build-env` conditioned on that action file's presence in the checked-out tree (`hashFiles` guard), so projects without the file skip setup in those jobs (releaser staging still applies under the publisher-boundary rule below). The template MUST NOT render, update, or delete anything under `.github/actions/setup-build-env/`. A failing setup action MUST fail the job visibly (no `continue-on-error`). The package job MUST preserve whole-matrix verification (every emitted cell verifies its package build) and MUST upload, under unique per-cell artifact names, each cell's packaged crate alongside the actual workspace lockfile that cell used — a committed workspace lockfile is preserved as-is, an untracked generated one is staged from the producer cell; the deterministic producer is the first emitted platform. `publish-crates-io` MUST download only the producer's staged crate and workspace lockfile into an isolated directory outside the checkout, MUST fail closed on missing, ambiguous, or mismatched inputs, MUST verify equivalence before publishing (workspace lockfile to workspace lockfile: a committed workspace lockfile differing from the staged one fails; otherwise the staged workspace lockfile is placed for packaging and a `--no-verify` repackage from the checked-out source must match the staged crate file-for-file including the packaged lockfile inside it, compared like-for-like; the archive lockfile must never be substituted for the workspace lockfile), and MUST then republish from the checked-out tag source with `cargo publish --locked --no-verify` under the existing tag, non-dry-run, and publication-enabled predicate, executing no setup or build-verification code; verification already happened in the package job. When no committed lockfile exists, the producer's staged workspace lockfile is authoritative for resolution and equivalence proves pair consistency (source, lockfile, crate) and differences from independently anchored tag inputs, not canonical resolution. Only the producer's inputs are equivalence-checked. Repository Cargo configuration is trusted as executable with publisher authority (credential providers and registry selection included), the trusted tag ref remains a stated assumption, and `--no-verify` packaging is unsandboxed trusted-toolchain execution, not a sandbox; isolated downloads are compared as regular archive members with duplicate, escaping, or link entries rejected. Jobs without a toolchain step (hygiene, publish-docs, publish-github, and the reusable release-gate call itself) MUST NOT gain this step from the template, and consumer custom jobs remain consumer-owned as today.

#### Scenario: Setup action present

- **WHEN** a consumer provides `.github/actions/setup-build-env/action.yml` (or `action.yaml`)
- **THEN** each listed job runs that action immediately after toolchain setup and before any build, test, package, or publish step

#### Scenario: Setup action absent

- **WHEN** a consumer provides no setup action file
- **THEN** no setup step executes and the compile-bearing jobs run as today apart from setup; releaser publishing still stages through the package job under the publisher-boundary rule (per-cell uploads and staged publish apply regardless)

#### Scenario: Setup action fails

- **WHEN** the consumer's setup action exits nonzero
- **THEN** the job fails at the setup step and no build, test, package, or publish step runs

#### Scenario: Publish job runs no setup or verification code

- **WHEN** a consumer provides a setup action, tags a release with publication enabled, and publishing runs (tag ref, non-dry-run)
- **THEN** verification runs in the package job with the setup action, and publish-crates-io republishes from the checked-out tag source with `--no-verify` after equivalence, executing no setup or build-verification code

#### Scenario: Staged package mismatch stops publishing

- **WHEN** the staged workspace lockfile differs from a committed workspace lockfile in the checked-out tag source (generated locks have no checked-in counterpart), or the repackaged contents differ from the producer archive
- **THEN** publish-crates-io fails closed before any upload

#### Scenario: Generated lockfile accepted from producer

- **WHEN** no committed lockfile exists and the producer stages its generated workspace lockfile
- **THEN** that staged lockfile is authoritative for resolution and equivalence passes on source/crate/lock pair consistency

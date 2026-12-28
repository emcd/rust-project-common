## Context

Crates with native build prerequisites (a downstream example builds via
Zig 0.15.2 and pins an Xcode version for SDK stub compatibility) must
provision that environment in every CI job that compiles: shared tester
lint/build/test, the tester documentation job, releaser
package/build-binaries, and docs builds (rustdoc can run build scripts).
The publish job itself must never compile or run consumer setup — it is
the credentialed boundary addressed below. Today the only way in is
editing template-owned `tester.yaml`/`releaser.yaml` (and, for the
shared tester, upstreaming edits), so every template update replays
consumer diffs as conflicts in owned files.

The consumer already owns `.github/actions/setup-build-env/action.yml`
(composite: Xcode selection on macOS, Zig install) — the missing piece
is a template-guaranteed invocation point.

## Goals / Non-Goals

**Goals:**

- One stable, documented injection point after toolchain setup in every
  compile-bearing tester/releaser job, activated purely by the consumer
  providing the action file.
- Zero setup change for projects without native prerequisites: no setup
  step executes. (Releaser staging — per-cell uploads, staged publish —
  applies to every publisher regardless.)
- The action file stays consumer-owned forever; template updates never
  touch it.

**Non-Goals:**

- No copier answer/flag: file presence is the opt-in. (A flag would
  render a step that fails hard when the file is missing, and adds an
  answer every consumer must carry for a concern most do not have.)
- No setup content in the template: Zig/CMake/protobuf/Xcode specifics
  are the consumer action's responsibility, including composite-action
  portability across the matrix OSes it runs on.
- No step in jobs without toolchain setup (hygiene, publish-docs,
  publish-github, the reusable release-gate call itself) and no step in
  the credentialed publish-crates-io job (boundary decision below); no
  change to custom consumer jobs, which already inject anything they need.

## Decisions

- **Presence-guarded `uses: ./.github/actions/...` step.** GitHub
  expressions cannot test for a local action's existence at workflow
  parse time, but a step-level `if:` with `hashFiles(...)` evaluates
  against the checked-out consumer tree after checkout, which is
  exactly when local actions resolve (including inside the shared
  reusable tester, where the checkout step materializes the caller's
  tree first). The guard accepts either `action.yml` or `action.yaml`.
  When absent, the step is skipped by the runner at zero cost; when
  present it runs consumer code with the job's existing
  `contents: read` permissions — the same trust already granted to
  consumer custom-gate workflows.
- **Immediately after `Set Up Toolchain` in the listed compile-bearing jobs.**
  Uniform placement (shared tester lint/build/test; rendered tester
  documentation job when documentation is enabled; releaser package,
  build-docs, build-binaries) keeps one rule to document and one
  copiertv assertion to pin. Build-docs and the tester documentation
  job are included because rustdoc generation can execute build
  scripts with native prerequisites (and the documentation job joins
  final-gate when enabled, so a missing setup there still blocks QA);
  publish-docs/publish-github never compile consumer code and stay
  untouched.
- **Publisher boundary by construction, not trust.** The
  `publish-crates-io` job carries `environment: crates-io` and job-level
  `id-token: write` (available to every step from job start), so no
  consumer setup or build-verification code runs there (subject to the
  trusted tag and repository Cargo configuration assumptions below),
  and no ordering claim is relied on for credential isolation. Instead
  the releaser stages Python-style. Whole-matrix verification is
  preserved: every package-matrix cell still verifies its build. Each
  cell uploads its packaged crate under a unique per-cell artifact name
  alongside the actual workspace lockfile it used — a committed
  workspace lockfile is preserved as-is (archive lockfiles differ by
  design in multi-member workspaces: the packaged lock omits unrelated
  members, so the archive lock must never be substituted for the
  workspace lock), while an untracked generated lockfile is staged
  from the producer cell. The deterministic producer is the first
  emitted platform (valid for arbitrary platform sets, including
  Windows-only); the publish job downloads only that producer's crate
  and workspace lockfile into an isolated directory outside the
  checkout and fails closed on missing, ambiguous, or mismatched
  inputs. Equivalence is checked like-for-like, not assumed: a
  committed workspace lockfile differing from the staged one fails
  (checked before any replacement); otherwise the staged workspace
  lockfile is placed for packaging and a `--locked --no-verify`
  repackage from the checked-out tag source must match the staged
  crate file-for-file, packaged lockfile included, comparing regular
  archive members without unsafe extraction (duplicate, absolute,
  escaping, or link/special-file entries are rejected). The comparison
  assumes stable identical inputs across the same run — source,
  lockfile, toolchain, package selection, Cargo configuration, and
  the registry snapshot frozen by the staged lockfile — with no
  intervening writers between producer and publish. Only then
  does the publish job republish from the checked-out source with
  `cargo publish --locked --no-verify` under the existing tag +
  non-dry-run + publication predicate. Cargo 1.98 has no
  publish-from-`.crate` mode and republishing an extracted `.crate`
  trips the reserved `Cargo.toml.orig` rule, so the staged crate is
  the verification anchor rather than the uploaded bytes — content
  equivalence only, since the final publish packages again;
  `--no-verify` packaging executes no build scripts or proc-macros
  (verified empirically with a marker build script) but is unsandboxed
  trusted-toolchain execution, not a sandbox. Producer authority over
  generated resolution is explicitly accepted: with no committed
  lockfile, a setup-preseeded valid resolution inside manifest
  constraints becomes the staged lockfile and equivalence passes on
  pair consistency (source, lockfile, crate) — equivalence proves
  pair consistency and differences from independently anchored tag
  inputs (committed lockfile, checked-out source), not canonical
  resolution, and matching names alone cannot attest which code
  verified a producer cell (cooperative same-run producers assumed).
  A setup action MUST NOT modify package source inputs — the
  equivalence check catches producer source mutation and publishing
  fails closed; other cells' inputs are not equivalence-checked.
  Repository Cargo configuration is trusted as executable with
  publisher authority (credential providers and registry selection
  included), and the trusted tag ref is a stated assumption: the
  publish job runs no builds for config runners/aliases to influence,
  but packaging reads config and the tag is the operator's release
  ref. A focused Tier-2 review of this boundary follows Tier-1
  clearance, routed separately.
- **Promotion discipline unchanged.** The shared-tester half ships as
  an immutable `@gha-X.Y` tag after fixture evidence (a fixture
  consumer whose setup action leaves a witness and affects the build,
  plus the stock fixtures proving no-change when absent); the float
  move remains operator-gated. The releaser half rides normal template
  updates.

## Risks / Trade-offs

- `hashFiles` matches against the runner workspace after checkout; an
  action placed only in a subdirectory or with another filename will
  not trigger — the guide documents the exact conventional path.
- Consumer actions execute arbitrary setup code in CI (network installs
  etc.) under `contents: read`. That is the consumer's own code in
  their own repo, the same posture as custom gate workflows; the
  template adds no new privilege — and the one credentialed job
  (`publish-crates-io`) is excluded by construction (see the publisher
  boundary decision), not by ordering.
- Staged publishing depends on the producer cell's crate and its actual
  workspace lockfile (committed preserved, generated staged): archive
  lockfiles differ by design in multi-member workspaces and must never
  be substituted for the workspace lockfile, so like-for-like comparison
  is mandatory and any missing/mismatched staging fails visibly.
- Composite actions must be portable to every OS whose jobs they join;
  a Linux-only setup script will fail macOS/Windows legs visibly. The
  guide states consumers own that matrix compatibility.

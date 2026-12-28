## Context

Today the rendered `.auxiliary/configuration/pre-commit.yaml` carries the fixup guard as the first local hook (`language: system`, entry `python3 .auxiliary/scripts/check-fixup-push.py`, `always_run`, `pass_filenames: false`, `require_serial`, `fail_fast`, `pre-push` only), and the template vendors the checker bytes at `template/.auxiliary/scripts/check-fixup-push.py`, pinned by SHA-256 in copiertv (`2914f68d…`, canonical `git-hooks-common` v1.0.0 payload). The live `quality-gates` spec normatively requires that vendored form.

`emcd/git-hooks-common` (Git Hooks Owner) already publishes the same hook for remote consumption: `.pre-commit-hooks.yaml` declares `check-fixup-push` with entry `scripts/check-fixup-push.py`, `language: unsupported_script`, `stages: [pre-push]`, `pass_filenames: false`, `always_run: true`, under the identical display name. The Python template consumes it as `- repo: https://github.com/emcd/git-hooks-common, rev: v1.0.0, - id: check-fixup-push, fail_fast: true`, and the package-free template switched the same way. The operator directed the Rust lane to adopt the same consumption (2026-12-28, relayed and accepted with the Documentation lane). One compatibility constraint comes with the remote manifest: it declares `language: unsupported_script`, which pre-commit versions before 4.4.0 reject, and manifest resolution precedes stage filtering, so an older dispatcher breaks every stage rather than only push (Tier-1 validated: 4.3.0 rejects the v1.0.0 manifest while 4.4.0 and the CI-pinned 4.6.2 accept it).

## Goals / Non-Goals

**Goals:**

- Rendered configurations consume the guard from `git-hooks-common` at exact rev `v1.0.0`; no vendored checker copy ships.
- Preserve current observable semantics: hygiene hooks run before the guard regardless of its refusal; the guard runs before the remaining local push gates; refusal behavior, hook id, and display name are unchanged; checker-only first-presented-update limits still apply.
- Validation pins the exact remote stanza and ordering in every variant, replacing the digest pin.

**Non-Goals:**

- Changing checker behavior, limits, or payload (owned by `git-hooks-common`).
- Changing hook ordering relative to hygiene or local gates beyond moving the guard's block.
- Touching any shared `xrepo--*` workflow (no `@gha` promotion).
- Replacing the exact-rev tag pin with a floating ref or a commit-SHA pin written by hand.

## Decisions

### Remote block placement preserves ordering semantics

Insert the `git-hooks-common` repo block between the file-hygiene repo block and the local repo block. Pre-commit executes hooks in configuration order, so this keeps the spec's two ordering guarantees: upstream hygiene hooks precede (and run before) the guard, and the guard precedes the remaining local push gates. This deliberately differs from the Python template, which places the block first; Rust's spec pins hygiene-before-guard, so block position is part of the contract and copiertv will pin it.

### Stanza carries only `fail_fast: true`

The hook definition in `git-hooks-common` already provides stage (`pre-push` only), `always_run`, and `pass_filenames: false`. The consumer stanza adds `fail_fast: true`, matching the current local stanza's refusal short-circuit and the Python precedent. The current local stanza's `require_serial: true` is dropped: the Git Hooks Owner confirmed at proposal stage that serial execution is unnecessary under remote consumption, because the framework path presents the update via environment variables and the checker then runs only read-only git queries, so parallel-batch execution cannot corrupt its inputs. The tag-string pin `v1.0.0` is likewise confirmed from the payload-owner side (exact immutable annotated tags, never moved); a copiertv assertion binding the tag to its peeled commit was considered optional and is not adopted.

Alternatives considered:

- Keep vendoring and re-pin the digest per lane: rejected by operator direction; it perpetuates duplicate payload copies and per-lane digest bumps.
- Pin the remote rev by full commit SHA instead of the `v1.0.0` tag: rejected for fleet uniformity; Python and package-free pin the tag string, and `git-hooks-common` tags are immutable by lane policy. Exactness comes from the tag never moving.
- Wrapper local hook that clones and invokes the checker itself: rejected; the pre-commit repo mechanism is the supported path and is what the other lanes run.

### Declare the dispatcher floor at the config root

The rendered configuration root carries `minimum_pre_commit_version: '4.4.0'`, and copiertv asserts the exact value in every variant. This makes the consumer-side requirement explicit at the point of failure instead of surfacing as a manifest-resolution error on old dispatchers, and it protects stages the guard never runs in. The consumer guide documents the accompanying upgrade path (upgrade the dispatcher, reinstall hooks as needed, expect the first uncached run to fetch the pinned rev before any stage executes).

Alternative considered: relying on consumers already running a current pre-commit (the CI pin is 4.6.2). Rejected: local dispatcher age is consumer-controlled and varies; the vendored form imposed no floor, so remote consumption introduces one and must declare it.

### Validation pins stanza and ordering, not payload bytes

Copiertv replaces the SHA-256 digest assertion with: exact repo URL, exact rev `v1.0.0`, hook id `check-fixup-push`, `fail_fast: true`, block order (hygiene, guard, local), and absence of the vendored script in renders. The pairing assertion (exact eligible hook IDs per stage) is reworked so the guard is the push-only exception sourced from the remote block rather than the first local hook. Payload correctness becomes `git-hooks-common`'s responsibility at the pinned rev, reviewed in that repo.

## Risks / Trade-offs

- [First run needs network to fetch the pinned rev, replacing hermetic vendoring] → Accepted by operator direction and fleet precedent; the rev pin keeps the fetched payload exact, and pre-commit caches it after first fetch.
- [Consumer dispatcher older than 4.4.0 rejects the remote manifest at resolution, breaking even hygiene-only commits] → Declared `minimum_pre_commit_version: '4.4.0'` floor with copiertv validation and a guide upgrade path (upgrade, reinstall as needed, first uncached fetch before any stage).
- [Tag mutability in `git-hooks-common` would silently change the payload] → Tags there are immutable by lane policy; the Rust pin names the exact tag string, matching Python and package-free.
- [Ownership split: payload bugs now surface from another repo] → The Git Hooks Owner is consulted at proposal stage; rev bumps are deliberate one-line template changes with copiertv pin updates.
- [Ordering drift if block placement changes casually] → Copiertv pins block order explicitly.

## Migration Plan

Consumers receive the change through their next template update as a reviewable diff: the vendored script is deleted and the pre-commit stanza is rewired. Consumers on pre-commit 4.4.0 or newer need no manual steps beyond the update. Consumers on older dispatchers must upgrade pre-commit to 4.4.0 or newer and reinstall hooks as needed as part of the update; the pinned rev is fetched uncached during hook installation or the first run at any stage (manifest resolution precedes stage filtering), so the fetch must be expected before even an ordinary hygiene commit. Rollback is reverting the template change (vendored copy and digest pin return) before consumers update. No shared-workflow promotion is involved.

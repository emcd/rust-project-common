## Why

The Rust template vendors its own byte-pinned copy of the fixup-guard checker (`SHA-256` pinned in copiertv), duplicating the canonical payload maintained in `emcd/git-hooks-common`. The Python and package-free templates already consume the checker from that repo at an exact rev, and the operator directed the Rust lane to converge on the same single consumption path (2026-12-28): one payload to review, one rev to bump, no per-lane vendored copies to keep byte-identical.

## What Changes

- The rendered pre-commit configuration consumes `check-fixup-push` from `https://github.com/emcd/git-hooks-common` at exact rev `v1.0.0` (remote repo block with `fail_fast: true`, ordered after the file-hygiene repos and before the local hooks), replacing the first local hook that runs `python3 .auxiliary/scripts/check-fixup-push.py`.
- The vendored checker `template/.auxiliary/scripts/check-fixup-push.py` is retired; the template ships no checker copy.
- The rendered configuration root declares `minimum_pre_commit_version: '4.4.0'`, because the canonical manifest's `unsupported_script` language is rejected by older dispatchers and manifest resolution precedes stage filtering, so the floor protects every stage, not just push.
- Copier template validation replaces the SHA-256 digest pin with an exact remote-stanza pin (repo, rev, hook id, ordering) and asserts no vendored checker renders; the pairing assertion is reworked for the guard living in a remote block.
- The consumer guide's Fixup Guard section documents remote consumption (pre-commit fetches the pinned rev on first run).
- Checker semantics are unchanged: checker-only guard, first-presented-update limits, early-warning status, and ordering (file-hygiene hooks run before the guard; the guard runs before the remaining local push gates).

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `quality-gates`: the fixup-guard requirement switches from a vendored, digest-pinned local checker to exact-rev remote consumption from `git-hooks-common`, with validation pinning the remote stanza instead of a payload digest.

## Impact

- Template: `.auxiliary/configuration/pre-commit.yaml.jinja` (block inserted, local guard hook removed) and deletion of `.auxiliary/scripts/check-fixup-push.py`.
- Validation: `.auxiliary/configuration/copiertv/general.toml` digest and wiring pins reworked; pairing assertion updated.
- Specs: live `quality-gates` requirement and scenario updated; consumer guide Fixup Guard section rewritten.
- Consumers: the next template update shows the vendored script deleted and the hook stanza rewired as a reviewable diff. Pre-commit fetches the pinned `git-hooks-common` rev on first run (network fetch replacing the hermetic vendored copy; exact-rev pinning keeps it reproducible). Consumers on pre-commit older than 4.4.0 must upgrade the dispatcher (and reinstall hooks as needed) as part of the update: older versions reject the remote manifest at resolution time, breaking even ordinary hygiene commits, and the first uncached run fetches the pinned rev before any stage executes. Hook id, name, stage, and refusal semantics are unchanged.
- No shared-workflow (`xrepo--*`) change, so no `@gha` tag or fixture promotion is needed.

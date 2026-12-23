## Why

Rendered projects have no push-boundary refusal for autosquash commits: a
`fixup!`, `squash!`, or `amend!` subject entering `master` or a `release-*`
branch is discovered only by review or after the push lands. The shared
checker is now released canonically (`emcd/git-hooks-common` v1.0.0) under
the fleet contract narrowed to the first update pre-commit presents, with
the legacy hook slot deliberately left free for Git LFS and other hooks.
Adopting it gives every rendered project the same early refusal without
any installer or legacy-slot step.

## What Changes

- Vendor `scripts/check-fixup-push.py` from `git-hooks-common` v1.0.0
  (SHA-256 `2914f68d2a8dd4679f6348ce9176112903fd2567949abeb5631473c83a36ed75`)
  into the template at `.auxiliary/scripts/check-fixup-push.py`, byte-identical.
- Wire `check-fixup-push` as the first local hook at the `pre-push` stage in
  the rendered pre-commit configuration, ahead of the remaining local push
  gates (upstream file-hygiene hooks precede the local repo).
- Amend the quality-gates pairing contract: the fixup guard joins fuzz and
  bench as a pinned push-only exception, with its first-presented-update
  limits stated normatively. No installer, no legacy-slot use.
- Pin the vendored digest and the hook wiring in copiertv validation for
  every render variant; document the guard semantics and limits in the
  consumer application guide.

## Capabilities

### New Capabilities

- None.

### Modified Capabilities

- `quality-gates`: the hooks requirement gains the unconditional pre-push
  fixup guard (pinned canonical vendoring, first-presented semantics,
  stated limits, early-warning-only authority) and the pairing assertion's
  push-only exception list gains the guard alongside fuzz and bench.

## Impact

- Affected template files: `template/.auxiliary/scripts/check-fixup-push.py`
  (new), `template/.auxiliary/configuration/pre-commit.yaml.jinja`.
- Validation: `.auxiliary/configuration/copiertv/general.toml` (pairing
  exception, digest pin, wiring pin).
- Documentation: `documentation/applying-template-updates.md` guard section.
- No shared tester change and no new template answer: the guard renders in
  every variant and the `gha` line is untouched. Consumers receive the hook
  on their next template update and activate it by reinstalling hooks per
  the existing update checklist.

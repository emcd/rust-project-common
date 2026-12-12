## Why

Merge and push are both integration points, but the template stages different suites on them: merges run only the fast gates while pushes run only the release gates. A merge that breaks release-mode behavior (or integration tests the fast suite does not cover) propagates to every teammate pulling the merged branch — the Litrpg lane shares one host across nearly 20 members — and a fast-forward or conflict-resolved-separate-commit merge can skip the merge hooks entirely. Merge-time and push-time gates should enforce the same integration suite, with the cheap per-commit suite kept for working feedback. Advisor consultation concurred, adding that the suite must be one shared definition and that conflict-resolved separate commits need a handoff rule, not more hook machinery.

## What Changes

- `template/.auxiliary/configuration/pre-commit.yaml.jinja`: fast hooks (clippy, fmt, linecheck, nextest, doctest) gain the `pre-push` stage; release hooks (release build, release nextest, release doctest) and the opt-in deny audit gain the `pre-merge-commit` stage, with deny additionally gaining `pre-push`. Fuzz and bench stay `pre-push`-only. `pre-commit` keeps the fast suite for working feedback.
- `documentation/applying-template-updates.md`: handoff rule for teams sharing a local integration ref — the integrator runs the same suite on the resolved candidate before committing it, and on a fast-forward target before advancing the shared ref (or credits equivalent evidence for that exact candidate).
- Spec deltas (quality-gates MODIFIED hook-staging requirement plus scenarios) and a copiertv pairing assertion that the pre-push integration set equals the pre-merge-commit integration set, so the stages cannot drift. No new hooks, inputs, versions, or CI workflow changes.

## Capabilities

### New Capabilities

- None.

### Modified Capabilities

- `quality-gates`: one MODIFIED requirement (merge-time and push-time gates enforce the same fast-plus-release integration suite; fuzz/bench stay push-only; shared-ref handoff rule). No CI workflow changes.

## Impact

- Consumers pick up heavier merge and push gates on next render/update: merges additionally run the release suite, pushes additionally run the fast suite. Infrequent integrations make this the accepted cost for not propagating hidden failures.
- Fast-forward merges and separate-commit conflict resolutions still bypass merge hooks by git mechanics; the handoff rule (not machinery) covers those paths.
- No CI, publisher, versioning, or input changes.

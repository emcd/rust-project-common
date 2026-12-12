## Context

`template/.auxiliary/configuration/pre-commit.yaml.jinja` stages the fast gates (clippy, fmt, linecheck, nextest, doctest) on `pre-commit` and `pre-merge-commit`, and the release gates (release build, release nextest, release doctest, plus opt-in fuzz/bench) on `pre-push`. The split dates to the merge-gate change, which priced merges cheaply. The operator's team-propagation argument reverses that pricing for shared branches: merges are infrequent, and a merged failure reaches every teammate. Advisor consultation agreed with the equivalence, with two additions this design carries: one shared suite definition so the stages cannot drift, and a handoff rule (not hook machinery) for the paths git mechanics excludes — fast-forward merges and conflict resolutions completed as separate commits, which run `pre-commit`, not `pre-merge-commit`.

## Goals / Non-Goals

**Goals:**

- Pre-merge-commit and pre-push enforce the same integration suite (fast plus release build/test/doctests), so a failure cannot propagate through a merge that the push gate would have caught, or vice versa.
- Keep per-commit feedback cheap: `pre-commit` stays fast-only.
- Keep stochastic and profiling gates out of the equivalence: bounded fuzz (nightly-dependent) and bench (profiling-oriented) stay `pre-push`-only.
- Make drift structurally impossible: one copiertv pairing assertion over the rendered hook stages, not duplicated lists to keep in sync.
- Cover the git-mechanics gaps with a handoff rule for shared local integration refs instead of forcing merge commits.

**Non-Goals:**

- No new hooks, inputs, versions, CI workflow, publisher, or attestation changes. The hook set is unchanged; only stage membership moves.
- No `--no-ff` mandate and no rebase-workflow changes. Fast-forward flows keep depending on the push gate; the handoff rule covers shared refs explicitly.
- No change to hygiene staging (upstream pins, template does not override) or the lockfile-bootstrap wrapper.

## Decisions

- **Extend stage membership, do not redefine suites** (over rewriting hook entries). Fast hooks add `pre-push`; release hooks add `pre-merge-commit`; the opt-in `cargo-deny` audit joins both as well, since it is deterministic and cheap once its database is cached. Entries, commands, `fail_fast`, and `always_run` semantics are untouched, so the diff is stage lists only.
- **Pairing asserted in copiertv, not in a shared YAML anchor** (over anchors or comments). The rendered config is what ships; the check pins the eligible integration ID set from the answers (fast plus release hooks, doctest IDs only with library shape, deny ID only when enabled) and asserts the pre-push set and the pre-merge-commit set each equal it exactly — equality alone would miss omissions from both sides. Push-only exceptions are pinned by name (bounded fuzz, bench); upstream hygiene hooks are scoped out (their pins are upstream's, the template does not override). Fuzz and bench stay `pre-push`-only (nightly-dependent, stochastic/profiling-oriented rather than integration gates).
- **Handoff rule lives in the apply guide, pinned by one spec sentence plus scenario** (over hook machinery or a new gate). Git mechanics (ff merges, separate-commit resolutions) cannot be fixed from the template; the rule tells the integrator what to run and what counts as evidence (same suite on the exact candidate, or equivalent evidence credited for it). The rule specifies a worktree and index matching the exact candidate (a bare checkout can leave either dirty, and a pre-push ref range selects files, not a checkout), a non-empty selection (`--all-files` where hooks could otherwise skip on empty selection), the supported automatic guarantee (installed hooks as configured), fast-forward timing (check before advancing the shared ref), and evidence contents (exact tree, relevant settings, both profiles).
- **Suite must include the intended integration tests** (Advisor condition). The nextest invocation already runs the full suite including `tests/` integration targets through the canonical config; the implementation evidence replays both stages on a fixture with an integration test that fails, showing both stages catch it.

## Risks / Trade-offs

- [Risk] Slower merges and pushes fleet-wide → Mitigation: accepted explicitly by the operator; integrations are infrequent, and the cost is bounded (deterministic suites only; fuzz/bench stay push-only).
- [Risk] Fast-forward-heavy teams see no merge-gate change → Mitigation: the handoff rule names the ff-target check explicitly; push gates still cover those flows.
- [Risk] A consumer with a legitimately slow integration suite pays on every push → Mitigation: suite membership is unchanged from what push already ran plus the fast gates; consumers split truly slow suites behind features by the existing hermetic doctrine, not by this change.

## Migration Plan

Template-only hook config change plus guide text. Consumers pick it up on next render/update; edited hook configs reconcile per the apply guide (project-owned files win, then re-verify). No action required beyond normal update; revertible by revert.

## Open Questions

- None. Implementation waits for Tier-1 proposal approval and operator signoff.

## 1. Vendor the checker

- [x] 1.1 Copy `scripts/check-fixup-push.py` from `git-hooks-common` v1.0.0 into `template/.auxiliary/scripts/` and verify SHA-256 `2914f68d2a8dd4679f6348ce9176112903fd2567949abeb5631473c83a36ed75`

## 2. Wire the hook and pin it

- [x] 2.1 Add `check-fixup-push` as the first local hook (`pre-push` stage only, `python3 .auxiliary/scripts/check-fixup-push.py`) in `template/.auxiliary/configuration/pre-commit.yaml.jinja`
- [x] 2.2 Widen the copiertv pairing assertion: guard as a pinned push-only exception and a no-CI-twin exclusion
- [x] 2.3 Add a copiertv validator pinning the rendered checker digest and the full hook stanza for every variant: first local hook, `pre-push` only, exact entry, `language: system`, `always_run: true`, `pass_filenames: false`, `fail_fast: true`

## 3. Document the contract

- [x] 3.1 Add a Fixup Guard section to `documentation/applying-template-updates.md` stating first-presented semantics and the canonical limits explicitly (later updates unexamined; creations/missing-old unpresented or synthesized, with synthesized ranges able to revisit merged side history; root-introducing names-only presentation resolving the local ref against protected tracking history with no FROM/TO range), and note in the hook-install principle that the guard needs no legacy install step

## 4. Validate

- [ ] 4.1 Run copiertv for all five variants and `openspec validate --all --strict`
- [ ] 4.2 Prove the installed wiring with a disposable real Git push from a rendered consumer: hooks installed from the rendered configuration with Git LFS `pre-push` preserved at `pre-push.legacy` and exercised, a protected empty `fixup!` commit refused before a downstream witness hook runs, and a clean update allowed

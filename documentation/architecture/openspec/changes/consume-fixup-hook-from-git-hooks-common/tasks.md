## 1. Rewire the rendered hook configuration

- [ ] 1.1 Insert the `git-hooks-common` repo block (rev `v1.0.0`, hook `check-fixup-push`, `fail_fast: true`) between the file-hygiene and local blocks in `template/.auxiliary/configuration/pre-commit.yaml.jinja`
- [ ] 1.2 Remove the local `check-fixup-push` hook from the local block
- [ ] 1.3 Delete `template/.auxiliary/scripts/check-fixup-push.py`
- [ ] 1.4 Declare `minimum_pre_commit_version: '4.4.0'` at the rendered configuration root

## 2. Rework validation pins

- [ ] 2.1 Replace the checker SHA-256 digest assertion in copiertv with the exact remote-stanza pin (repo, rev, hook id, `fail_fast`), block-ordering assertion, and exact `minimum_pre_commit_version: '4.4.0'` root assertion
- [ ] 2.2 Rework the pairing assertion so the fixup guard is the push-only exception from the remote block, and assert no vendored checker script renders
- [ ] 2.3 Prove the exact-stanza assertion rejects overrides, duplicate guard blocks, and block-order drift (mutated-render negatives)

## 3. Document the consumption change

- [ ] 3.1 Rewrite the Fixup Guard section of `documentation/applying-template-updates.md` for remote consumption at the pinned rev, preserving the stated limits and ordering, and covering the pre-4.4.0 dispatcher upgrade path: upgrade pre-commit, reinstall hooks as needed, and expect the first uncached fetch to resolve the manifest before any stage runs

## 4. Validate

- [ ] 4.1 Run copiertv for all five variants
- [ ] 4.2 Run `openspec validate --all --strict`
- [ ] 4.3 Installed-framework evidence on a scratch consumer with hooks installed from the rendered configuration: a clean protected-branch update passes the remote guard and reaches a downstream witness hook, an empty `fixup!` update is refused before the witness, and an unrelated hygiene stage resolves the remote manifest successfully
- [ ] 4.4 Migration evidence: an unmodified vendored-state consumer updated through Copier to the new template keeps a working installed guard

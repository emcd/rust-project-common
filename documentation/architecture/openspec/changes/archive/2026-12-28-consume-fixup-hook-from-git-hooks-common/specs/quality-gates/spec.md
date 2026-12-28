## MODIFIED Requirements

### Requirement: Hooks use the pre-commit framework
The template MUST render `.auxiliary/configuration/pre-commit.yaml` for the pre-commit framework. It MUST NOT install hooks by copying shell scripts into `.git/hooks`. The pre-commit stage MUST consist of clippy with `-D warnings` and no default features on all targets, rustfmt `--check`, linecheck, nextest with zero tests tolerated as a warning, an explicit `--config-file .auxiliary/configuration/nextest.toml`, and no default features, and, when the crate shape includes library, a doctest gate running `bash -c 'test -f Cargo.lock || cargo generate-lockfile; exec cargo test --doc --locked'`, and the standard file-hygiene hooks: large-file, filename-case-conflict, merge-conflict-marker, symlink, VCS-permalink, destroyed-symlink, private-key, mixed-line-ending, JSON, TOML, and YAML checks, plus end-of-file and trailing-whitespace fixers. The doctest gate MUST be rendered only when the crate shape includes library. The same fast gates MUST also run at the `pre-merge-commit` and `pre-push` stages, so neither merges nor pushes bypass them through the supported installed-hook invocation. The `pre-merge-commit` and `pre-push` stages MUST enforce one paired local suite: the fast gates above plus release build with no default features (`cargo build --release --locked --all-targets --no-default-features`), release nextest with zero tests tolerated as a warning, an explicit `--config-file .auxiliary/configuration/nextest.toml`, and no default features (`cargo nextest run --no-default-features --release --locked --no-tests=warn --config-file .auxiliary/configuration/nextest.toml`), and, when the crate shape includes library, a release doctest gate (`cargo test --doc --release --locked`), each with the lockfile bootstrap, plus, when enabled, the `cargo-deny` audit, which already runs at merge and additionally runs at push. When fuzzing is enabled, a bounded `cargo fuzz` run MUST be a pre-push hook. When benchmarking is enabled, a `cargo bench` run MUST be a pre-push hook. A `check-fixup-push` hook MUST render unconditionally at the `pre-push` stage only, consumed from `https://github.com/emcd/git-hooks-common` at exact rev `v1.0.0` with `fail_fast: true`, in a repo block ordered after the upstream file-hygiene repos and before the local hooks, so the push gates refuse a presented protected-branch update (`master` or `release-*`) introducing `fixup!`, `squash!`, or `amend!` subjects before the remaining local push gates run; the upstream file-hygiene hooks precede the guard and run before it regardless of its refusal. The template MUST NOT vendor a checker copy, the rendered configuration root MUST declare `minimum_pre_commit_version: '4.4.0'`, and copier template validation MUST pin the exact remote block (repo, rev, hook id), its ordering, and the version floor for every variant. The guard inspects at most the first update pre-commit presents: later updates in a multi-ref push are unexamined, deletions are ignorable, and creations or missing-old contexts may be unpresented, carry a synthesized range, or present ref names with no FROM/TO range, under the checker's documented limits. The guard is an early warning only; repository-side enforcement remains authoritative, and the template MUST NOT install the checker into the legacy hook slot or any copied `.git/hooks` script. The mandatory merge-time gates are exactly the paired suite; neither stage may drift from the other, enforced by the copiertv pairing assertion over exact eligible hook IDs with fuzz, bench, and the fixup guard pinned as the only push-only exceptions; hygiene hooks run at merge per their upstream stage pins, which the template does not override. Merge-stage gates behave exactly as on ordinary commits, including lockfile bootstrap; if a hook modifies tracked files, pre-commit fails the merge visibly rather than completing it silently.

#### Scenario: Hooks are installed

- **WHEN** a consumer installs hooks from the rendered configuration
- **THEN** the pre-commit framework runs that file and no template hook is a copied script under `.git/hooks`

#### Scenario: Merge commit runs fast gates

- **WHEN** a consumer creates a merge commit with hooks installed
- **THEN** the clippy, fmt, linecheck, nextest, and (for library crates) doctest hooks run at `pre-merge-commit` and a violation blocks the merge

#### Scenario: Push runs release gates

- **WHEN** a consumer pushes with hooks installed
- **THEN** the release build, release nextest, and (for library crates) release doctest hooks run at `pre-push` and a violation blocks the push

#### Scenario: Doctests execute

- **WHEN** a consumer commits a doc comment containing a failing code example
- **THEN** the doctest gate fails before the commit completes

#### Scenario: Fresh scaffold with no tests

- **WHEN** a consumer commits to a rendered project that has no tests yet
- **THEN** the nextest gate warns about zero tests and passes instead of failing

#### Scenario: Push runs fast gates

- **WHEN** a consumer pushes with hooks installed
- **THEN** the clippy, fmt, linecheck, nextest, and (for library crates) doctest hooks also run at `pre-push` and a violation blocks the push

#### Scenario: Merge runs release gates

- **WHEN** a consumer creates a merge commit with hooks installed
- **THEN** the release build, release nextest, and (for library crates) release doctest hooks also run at `pre-merge-commit` and a violation blocks the merge

#### Scenario: Shared-ref handoff covers mechanics gaps

- **WHEN** an integrator resolves conflicts as a separate commit or advances a shared ref by fast-forward
- **THEN** the worktree and index match the exact candidate and the same suite runs on it before committing or advancing, or equivalent evidence is credited for that exact tree, naming the exact tree, the relevant settings, and both profiles; fast-forward targets are checked before advancing the shared ref

#### Scenario: Presented fixup push refused

- **WHEN** a consumer pushes an ordinary update to `master` or a `release-*` branch introducing a `fixup!` subject with hooks installed
- **THEN** the `check-fixup-push` hook refuses the push before the remaining local push gates run

#### Scenario: Remote checker stanza pinned

- **WHEN** any copiertv variant renders
- **THEN** the rendered configuration consumes `check-fixup-push` from `git-hooks-common` at exact rev `v1.0.0` with `fail_fast: true`, in a repo block after the file-hygiene repos and before the local hooks at `pre-push` only, declares `minimum_pre_commit_version: '4.4.0'` at its root, and no vendored checker script renders

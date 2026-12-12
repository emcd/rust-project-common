## MODIFIED Requirements

### Requirement: Hooks use the pre-commit framework
The template MUST render `.auxiliary/configuration/pre-commit.yaml` for the pre-commit framework. It MUST NOT install hooks by copying shell scripts into `.git/hooks`. The pre-commit stage MUST consist of clippy with `-D warnings` and no default features on all targets, rustfmt `--check`, linecheck, nextest with zero tests tolerated as a warning, an explicit `--config-file .auxiliary/configuration/nextest.toml`, and no default features, and, when the crate shape includes library, a doctest gate running `bash -c 'test -f Cargo.lock || cargo generate-lockfile; exec cargo test --doc --locked'`, and the standard file-hygiene hooks: large-file, filename-case-conflict, merge-conflict-marker, symlink, VCS-permalink, destroyed-symlink, private-key, mixed-line-ending, JSON, TOML, and YAML checks, plus end-of-file and trailing-whitespace fixers. The doctest gate MUST be rendered only when the crate shape includes library. The same fast gates MUST also run at the `pre-merge-commit` and `pre-push` stages, so neither merges nor pushes bypass them through the supported installed-hook invocation. The `pre-merge-commit` and `pre-push` stages MUST enforce one paired local suite: the fast gates above plus release build with no default features (`cargo build --release --locked --all-targets --no-default-features`), release nextest with zero tests tolerated as a warning, an explicit `--config-file .auxiliary/configuration/nextest.toml`, and no default features (`cargo nextest run --no-default-features --release --locked --no-tests=warn --config-file .auxiliary/configuration/nextest.toml`), and, when the crate shape includes library, a release doctest gate (`cargo test --doc --release --locked`), each with the lockfile bootstrap, plus, when enabled, the `cargo-deny` audit, which already runs at merge and additionally runs at push. When fuzzing is enabled, a bounded `cargo fuzz` run MUST be a pre-push hook. When benchmarking is enabled, a `cargo bench` run MUST be a pre-push hook. The mandatory merge-time gates are exactly the paired suite; neither stage may drift from the other, enforced by the copiertv pairing assertion over exact eligible hook IDs with fuzz and bench pinned as the only push-only exceptions; hygiene hooks run at merge per their upstream stage pins, which the template does not override. Merge-stage gates behave exactly as on ordinary commits, including lockfile bootstrap; if a hook modifies tracked files, pre-commit fails the merge visibly rather than completing it silently.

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

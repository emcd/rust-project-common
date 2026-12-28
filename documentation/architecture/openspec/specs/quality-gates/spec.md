# quality-gates

## Purpose

Pre-commit hooks, CI parity, platform matrix, and line budgets.

## Requirements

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

### Requirement: Consumer build-environment setup hook

The shared tester lint, build, and test jobs, the rendered tester documentation job when documentation is enabled, and the rendered releaser package, build-docs, and build-binaries jobs MUST run a consumer-owned build-environment setup action when the consumer provides one: immediately after `Set Up Toolchain`, a step MUST invoke `./.github/actions/setup-build-env` conditioned on that action file's presence in the checked-out tree (`hashFiles` guard), so projects without the file skip setup in those jobs (releaser staging still applies under the publisher-boundary rule below). The template MUST NOT render, update, or delete anything under `.github/actions/setup-build-env/`. A failing setup action MUST fail the job visibly (no `continue-on-error`). The package job MUST preserve whole-matrix verification (every emitted cell verifies its package build) and MUST upload, under unique per-cell artifact names, each cell's packaged crate alongside the actual workspace lockfile that cell used — a committed workspace lockfile is preserved as-is, an untracked generated one is staged from the producer cell; the deterministic producer is the first emitted platform. `publish-crates-io` MUST download only the producer's staged crate and workspace lockfile into an isolated directory outside the checkout, MUST fail closed on missing, ambiguous, or mismatched inputs, MUST verify equivalence before publishing (workspace lockfile to workspace lockfile: a committed workspace lockfile differing from the staged one fails; otherwise the staged workspace lockfile is placed for packaging and a `--no-verify` repackage from the checked-out source must match the staged crate file-for-file including the packaged lockfile inside it, compared like-for-like; the archive lockfile must never be substituted for the workspace lockfile), and MUST then republish from the checked-out tag source with `cargo publish --locked --no-verify` under the existing tag, non-dry-run, and publication-enabled predicate, executing no setup or build-verification code; verification already happened in the package job. When no committed lockfile exists, the producer's staged workspace lockfile is authoritative for resolution and equivalence proves pair consistency (source, lockfile, crate) and differences from independently anchored tag inputs, not canonical resolution. Only the producer's inputs are equivalence-checked. Repository Cargo configuration is trusted as executable with publisher authority (credential providers and registry selection included), the trusted tag ref remains a stated assumption, and `--no-verify` packaging is unsandboxed trusted-toolchain execution, not a sandbox; isolated downloads are compared as regular archive members with duplicate, escaping, or link entries rejected. Jobs without a toolchain step (hygiene, publish-docs, publish-github, and the reusable release-gate call itself) MUST NOT gain this step from the template, and consumer custom jobs remain consumer-owned as today.

#### Scenario: Setup action present

- **WHEN** a consumer provides `.github/actions/setup-build-env/action.yml` (or `action.yaml`)
- **THEN** each listed job runs that action immediately after toolchain setup and before any build, test, package, or publish step

#### Scenario: Setup action absent

- **WHEN** a consumer provides no setup action file
- **THEN** no setup step executes and the compile-bearing jobs run as today apart from setup; releaser publishing still stages through the package job under the publisher-boundary rule (per-cell uploads and staged publish apply regardless)

#### Scenario: Setup action fails

- **WHEN** the consumer's setup action exits nonzero
- **THEN** the job fails at the setup step and no build, test, package, or publish step runs

#### Scenario: Publish job runs no setup or verification code

- **WHEN** a consumer provides a setup action, tags a release with publication enabled, and publishing runs (tag ref, non-dry-run)
- **THEN** verification runs in the package job with the setup action, and publish-crates-io republishes from the checked-out tag source with `--no-verify` after equivalence, executing no setup or build-verification code

#### Scenario: Staged package mismatch stops publishing

- **WHEN** the staged workspace lockfile differs from a committed workspace lockfile in the checked-out tag source (generated locks have no checked-in counterpart), or the repackaged contents differ from the producer archive
- **THEN** publish-crates-io fails closed before any upload

#### Scenario: Generated lockfile accepted from producer

- **WHEN** no committed lockfile exists and the producer stages its generated workspace lockfile
- **THEN** that staged lockfile is authoritative for resolution and equivalence passes on source/crate/lock pair consistency

### Requirement: CI runs the same config for one stage

The tester MUST run its gates through the versioned cross-repo reusable workflow `xrepo--tester.yaml` instead of rendered inline steps, calling it once with cargo-profile `dev` and once with cargo-profile `release` in parallel. Every call MUST run lint (clippy with `-D warnings`, rustfmt `--check`, linecheck), then build, then test plus doctests for library crates, as explicit steps on every target platform — not by invoking the pre-commit runner. The dev call MUST NOT run pre-push hooks or live hooks. The shared dev test job MUST additionally run a report-only coverage leg after the suite steps: a separate toolchain-component step (`rustup component add llvm-tools-preview`, timeout 5, leaving the required toolchain setup untouched), a pinned install (`cargo install cargo-llvm-cov --version 0.9.2 --locked`, timeout 10, gated on the component step's successful outcome), a coverage run via the nextest driver with the gates' exact flags plus the lockfile bootstrap into a fresh isolated path (`${{ runner.temp }}/coverage/lcov.info`, timeout 10, gated on the install step's successful outcome), a validation step gated on the coverage step's successful outcome that checks the fresh report is non-empty, complete, and meaningful (per-record: nonempty `SF:`, numeric `DA:` line and hit counts with at least one `DA:` per record, every record closed by `end_of_record` with the trailing newline optional, timeout 1, warn-and-omit otherwise), and an lcov upload via pinned `actions/upload-artifact@v7` with a per-cell name, the isolated path, timeout 5, `if-no-files-found: warn`, and a run condition requiring the validation step's successful outcome — warn and omit without a fresh usable report, including empty suites. Each coverage-only step MUST soft-fail (`continue-on-error`) with visible diagnostics; coverage MUST feed no `needs` entry, MUST NOT change any gate verdict, and MUST NOT enforce any threshold. Doctests are excluded from the leg. The release call MUST run the release build, release nextest with zero tests tolerated as a warning, and release doctests for library crates. The reusable workflow MUST declare `platforms`, `cargo-profile` (validated string), and `has-library` inputs and fan out internally, MUST reject unknown profiles and any `platforms` entry outside the supported runner/target mapping in a leading validation step, and MUST NOT interpolate input values into shell source, MUST pin its tool dependencies, and MUST install project hook dependencies before the gate. All cross-repo `uses:` calls MUST declare explicit `permissions: contents: read` or less; the shared callee MUST require no more than `contents: read` and accept no secrets. Local `package` and `hygiene` jobs MUST run with least-privilege permissions and set `persist-credentials: false` on checkouts that never push; write and OIDC privileges stay confined to the existing local publisher jobs, and no permissions block relies on consumer repo defaults. The tester MUST trigger on `pull_request`, never on privileged `pull_request_target` execution of PR code. The test runner MUST be nextest; a doctest-only runner MAY accompany it. Both profiles are mandatory gates on every selected OS by CPU pair, except a step scoped out as genuinely inapplicable. The tester MUST render exactly one non-matrix `final-gate` job that branch protection targets: it runs after all gate jobs including `custom` whenever custom CI is enabled and including `documentation` whenever documentation is enabled, with `if: always()`, and fails unless every needed result is `success`, so required checks name one stable context instead of per-platform names. The tester MUST also render exactly one single-runner `hygiene` job running the file-hygiene hook IDs (large-file, filename-case-conflict, merge-conflict-marker, symlink, VCS-permalink, destroyed-symlink, private-key, mixed-line-ending, JSON, TOML, and YAML checks, plus end-of-file and trailing-whitespace fixers) via the pre-commit runner with an explicit hook list. The local pre-commit hook configuration is unaffected by this requirement; a copiertv assertion MUST verify every gated CI step command matches its hook entry modulo the lockfile-bootstrap wrapper, and MUST fail validation for any CI command with no twin outside the explicit no-twin allowlist (dev builds, setup and toolchain steps, lockfile generation, packaging, attestation, artifact upload and download, release creation and upload, and the explicit hygiene hook-ID list, the dev-only coverage-only setup/run/validate/upload/report steps defined above, and documentation-build setup, rustdoc and guide build, single-platform coverage staging, site assembly, and site upload steps). When the consumer enables custom CI, the tester MUST render exactly one additional `custom` job that calls the `./.github/workflows/local--tester.yaml` reusable workflow at job level with explicit `contents: read` permissions and no secrets, passing the full `platforms` array with `cargo-profile: dev`, needing only `initialize`. The custom call MUST pass exactly the two typed inputs — `platforms` (string carrying a JSON-encoded array) and `cargo-profile` (string) — and MUST NOT pass `has-library`, which the shared call requires but the custom contract omits; the callee MAY declare additional non-required inputs with defaults. Fan-out happens inside the called workflow in both cases, and the caller never fans out. When custom CI is enabled and no consumer-authored `local--tester.yaml` exists, the template MUST render a starting-point stub there instead, and that stub MUST fail loudly with implementation instructions rather than pass. The stub MUST declare the required inputs and an explicit `permissions: contents: read` block as its starting point. The custom job MUST be omitted byte-entirely when custom CI is disabled, MUST NOT be hidden behind a runtime condition, and MUST be part of the mandatory gate set whenever rendered. The releaser MUST render exactly one local `package` job per selected platform that runs regardless of custom CI, dry-run mode, and publication flags. The package job MUST build the packaged crate (no verify bypass) so missing resources fail there instead of at publish time. `publish-crates-io` and `build-binaries` MUST wait on whole-`platforms` release-gate success and `package` success, plus `custom-release` success whenever rendered; the publishers keep their existing tag, dry-run, and publication predicates and their credential and attestation protections unchanged. When the consumer enables custom release CI under the same single answer, the releaser MUST render exactly one additional `custom-release` job calling the `./.github/workflows/local--releaser.yaml` with the full `platforms` array and `cargo-profile: release`, needing only `initialize`; `publish-crates-io` and `build-binaries` MUST additionally wait on it; `publish-github` MUST wait transitively via `build-binaries`, unconditionally whenever that publisher exists. Custom jobs are self-contained verifications (they check out and build what they need themselves). The same stub, omission, no-hiding, no-secrets, and no-`has-library` rules apply; both job-level `uses:` calls MUST carry explicit `contents: read` and no secrets. Both stub paths MUST be `_skip_if_exists`-protected so consumer implementations are never overwritten. When the consumer enables documentation, the tester MUST render exactly one additional single-runner `documentation` job needing only `initialize`, MUST omit it byte-entirely when documentation is disabled, MUST NOT hide it behind a runtime condition, and MUST include it in the mandatory gate set whenever rendered. The documentation job MUST build the rustdoc and guide artifacts, stage a soft-fail single-platform `lcov.info` under the coverage leg's chained gating and strict report validation (feeding no verdict beyond the job itself), assemble the site with the pinned doxite, and upload the website tree as an artifact; it MUST NOT publish and MUST run with least-privilege permissions. The releaser MUST render exactly one additional read-only credentials-off `build-docs` job whenever documentation is enabled, needing `initialize`, `release-gates`, and `package` success plus `custom-release` success whenever rendered, running on any tag ref with a pre-checkout guard step that MUST fail visibly unless the environment-passed tag matches `v[0-9]+[.].*` (a literal dot after the digits, covering both invalid classes: no literal dot and no `v<digits>.` form), building the species trees and uploading only the static species artifact; and exactly one `publish-docs` publisher needing `build-docs`, running only when dry-run is disabled on any tag ref, with the same tag-pattern guard executed before its credentialed checkout, downloading only this run's species artifact by name (native same-run download with no REST token or run-id override) into isolated staging outside the credentialed checkout, positively validating species roots and permitted types/paths there and staging only the accepted species directories (artifact content MUST NOT reach release configuration, templates, workflow, or Git metadata), executing no consumer builds, tests, or preprocessors and running no Cargo installs, archiving history through pinned doxite production mode with step-scoped bot identity and the tag passed through the environment and deploying the complete assembled tree through the GitHub Pages artifact deployment, holding `contents: write` (as `publish-github` already does), `pages: write`, and `id-token: write` with persisted checkout credentials confined to that job as the sole persisted-checkout exception, and MUST declare per-repository concurrency (`publication-${{ github.repository }}`) with `cancel-in-progress: false` so serialization runs from the extant archive read through completed deployment and a superseded queued run cancels before reading or deploying. No other job MUST wait on `publish-docs`; `publish-crates-io`, `build-binaries`, and `publish-github` MUST NOT wait on it, and their existing predicates and credential protections are unchanged. `persist-credentials: false` continues to apply to every rendered checkout that never pushes, with `publish-docs` the sole pinned exception.

#### Scenario: Gates job on pull request

- **WHEN** a pull request runs the tester
- **THEN** the shared dev gate runs lint, build, and tests explicitly without invoking the pre-commit runner, and does not run pre-push hooks

#### Scenario: Release track runs in parallel

- **WHEN** a pull request runs the tester
- **THEN** the shared release gate runs the release build, release tests, and release doctests when `has-library`, alongside the dev gate

#### Scenario: Rendered workflows pass the template's own gates

- **WHEN** a consumer renders the template
- **THEN** every rendered file already satisfies the hygiene hooks with no fixer rewrites

#### Scenario: Custom CI disabled

- **WHEN** a consumer renders the template with custom CI off
- **THEN** the tester contains no custom job and no reference to any local workflow file

#### Scenario: Custom CI enabled

- **WHEN** a consumer enables custom CI and provides `local--tester.yaml`
- **THEN** the tester runs the consumer workflow as an independent gate alongside the template gates

#### Scenario: Custom CI enabled without the file

- **WHEN** a consumer enables custom CI but provides no `local--tester.yaml`
- **THEN** the template renders a stub that fails loudly with implementation instructions instead of passing silently

#### Scenario: Custom call carries no library shape

- **WHEN** a consumer enables custom CI
- **THEN** the custom call passes `platforms` and `cargo-profile` only, and the consumer workflow encodes library-ness directly instead of receiving it

#### Scenario: Required checks name one gate per workflow

- **WHEN** branch protection requires the tester to pass
- **THEN** it names the single `final-gate` job, which fails unless every gate job in the tester succeeded

#### Scenario: Hygiene runs as an explicit job

- **WHEN** a pull request runs the tester
- **THEN** a single-runner hygiene job runs the file-hygiene hook IDs without invoking the full pre-commit stage

#### Scenario: Dev suite with usable coverage report

- **WHEN** the shared tester runs the dev-profile suite, the coverage run succeeds, validation confirms a fresh usable report, and the upload succeeds
- **THEN** an lcov artifact is uploaded for that cell alongside the passing gates

#### Scenario: Empty suite keeps warn semantics

- **WHEN** a crate has no tests yet
- **THEN** the coverage leg warns, omits the artifact, and passes with no numeric floor promised and no threshold enforced

#### Scenario: Coverage-only failure leaves gates green

- **WHEN** a coverage setup, run, validate, upload, or timeout step fails while all gates pass
- **THEN** the job result stays green with the failure visible in the log, no artifact is published, and final-gate stays green

#### Scenario: Release profile runs no coverage

- **WHEN** the shared tester runs the release profile on any cell
- **THEN** no coverage step runs and no lcov artifact is expected

#### Scenario: Package job verifies the packaged build

- **WHEN** the releaser runs the package job on a crate whose packaged tree cannot build
- **THEN** the package job fails and no publisher runs

#### Scenario: Documentation disabled

- **WHEN** a consumer renders the template with documentation off
- **THEN** the tester and releaser contain no documentation, build-docs, or publish-docs job, and `final-gate` needs neither

#### Scenario: Documentation enabled

- **WHEN** a consumer renders the template with documentation on
- **THEN** the tester renders the single-runner documentation job inside `final-gate`, copiertv pin agreement holds for the documentation tools, and the rendered files still pass every other gate unchanged

### Requirement: Selected OS and CPU pairs are real jobs

Operating system and CPU architecture MUST be separate answers. Linux and macOS, and both x86-64 and arm64, MUST be selected by default. Windows MUST default off. The workflow matrix MUST be the cartesian product of the selected values minus the pairs listed in the `platform_exclusions` answer (default excludes the macOS x86-64 pair, so macOS cells exist only for arm64 unless a project explicitly removes that exclusion). The initializer MUST emit only selected, nonexcluded pairs, MUST fail visibly with migration guidance when a selected operating system would emit no cells or when no platform would be emitted, and tester and releaser MUST consume those outputs. The shared tester MUST continue to accept the legacy macOS x86-64 tuple so unchanged `gha-1` consumers keep validating; removing it from the allowlist is a separately promoted major change. The template MUST render initializer, tester, and releaser workflows; the releaser MUST publish to crates.io only when publication is enabled. Release build, test, and package gates MUST run in each emitted cell; publication MUST be a single non-matrix publish job that depends on the success of the entire matrix and MUST be rendered only when publication is enabled. When Windows is selected, a Windows cell MUST exist for each selected, nonexcluded CPU architecture and for no other. Each emitted pair MUST run its applicable build, test, and mandatory quality gates; a platform-specific hook MAY be scoped out only where it is genuinely inapplicable; an unsupported mandatory step MUST fail visibly; and the template MUST NOT emit a pair and then exclude it from those gates.

#### Scenario: Default platforms

- **WHEN** a consumer accepts default platform answers
- **THEN** the matrix contains Linux on both x86-64 and arm64 and macOS on arm64 only, and contains no Windows job

#### Scenario: Windows selected with both CPUs

- **WHEN** a consumer selects Windows and both x86-64 and arm64 with the default `platform_exclusions`
- **THEN** the matrix adds Windows x86-64 and Windows arm64 as jobs that run the mandatory gates

#### Scenario: Windows selected with x86-64 only

- **WHEN** a consumer selects Windows and only x86-64 with the default `platform_exclusions` (macOS not selected)
- **THEN** the matrix contains a Windows x86-64 job running the mandatory gates and no Windows arm64 job, and no initializer rejection fires

#### Scenario: Mandatory gate has no equivalent

- **WHEN** an emitted OS and CPU pair has no equivalent for a mandatory gate
- **THEN** that gate fails the job and is not skipped

#### Scenario: macOS selected with both CPUs

- **WHEN** a consumer selects macOS and both x86-64 and arm64 with the default `platform_exclusions`
- **THEN** the matrix contains a macOS arm64 job and no macOS x86-64 job, while Linux and Windows x86-64 selection is unchanged

#### Scenario: macOS selected with x86-64 only

- **WHEN** a consumer selects macOS and only x86-64 with the default `platform_exclusions`
- **THEN** the initializer fails visibly with migration guidance instead of silently emitting no macOS cell

#### Scenario: Default exclusion removed

- **WHEN** a consumer sets `platform_exclusions` to `[]` and selects macOS with both CPUs
- **THEN** the matrix contains macOS x86-64 and macOS arm64 jobs, validated by the unchanged shared tester tuple

#### Scenario: Custom non-macOS exclusion

- **WHEN** a consumer selects Windows and both x86-64 and arm64 with `platform_exclusions` set to `[macos:x86_64, windows:arm64]`
- **THEN** the matrix contains a Windows x86-64 job and no Windows arm64 job, with the mandatory gates on the emitted pairs

### Requirement: CI builds with the toolchain pin

The normal build MUST use the channel in root `rust-toolchain.toml`. The template MUST NOT add a second job that builds with a different compiler.

#### Scenario: Default toolchain

- **WHEN** `rust-version` is `1.98`
- **THEN** the build job uses toolchain `1.98` and no other compiler job is rendered

### Requirement: linecheck is always present

The template MUST always render the linecheck hook, config, and CI install. It MUST NOT offer an answer to disable linecheck. The initial config MUST warn at 800 and error at 1000. Thresholds and exclusions MUST be project-owned after the first copy; the linecheck config file MUST use `_skip_if_exists` so a later update MUST NOT overwrite them.

#### Scenario: Project is rendered

- **WHEN** a consumer generates a project
- **THEN** the linecheck hook, config, and CI install all exist, and the config starts at warn 800 and error 1000

#### Scenario: Consumer edits thresholds

- **WHEN** a consumer changes the linecheck warn or error numbers and then runs `copier update`
- **THEN** those numbers remain the consumer's values

### Requirement: Nextest config is rendered
The template MUST render a default `.auxiliary/configuration/nextest.toml` carrying no behavioral tuning, and MUST list it in `_skip_if_exists` so later copies and updates never overwrite consumer tuning. Every template nextest invocation MUST pass `--config-file` naming that path.

#### Scenario: Project is rendered

- **WHEN** a consumer generates a project
- **THEN** the config file exists with no tuning, and every nextest entry names it

#### Scenario: Consumer tunes nextest

- **WHEN** a consumer edits the config and then runs `copier update`
- **THEN** those edits remain the consumer's values

### Requirement: Cross-repo workflows are versioned releases

Every change to a file under repo-root `.github/workflows/xrepo--*.yaml` MUST cut an immutable `@gha-X.Y` tag and MUST advance the floating `@gha-N` major tag, unless the change is breaking, in which case a new major series begins. Rendered callers MUST pin the floating major by default. The floating major MUST NOT advance to a candidate unless every promotion fixture caller reports its expected verdict for that exact candidate commit. Fixture callers live on dedicated template-owned `fixture/*` branches, separate from the candidate commit: a committed fixture cannot name its own commit SHA and job-level `uses:` takes no expressions. Jobs in a called workflow check out the caller repository at the caller ref while the template root has no Cargo.toml, so each caller branch MUST hold a real rendered crate at its checkout root. The `fixture/promotion-lib` caller (library-bearing crate, `has-library` true) and the `fixture/promotion-bin` caller (binary-only crate, `has-library` false) MUST be green on dev and release; the `fixture/promotion-red` caller (deliberate gate violation) MUST fail in the gate step, and a bogus-`cargo-profile` dispatch MUST fail in the leading validation step. Controls MUST fail for their intended validator/gate reason, never for workflow-resolution or checkout errors. Tag creation, update, and deletion for shared-workflow refs and floating majors MUST be restricted to the operator-owned promotion process, and published immutable `@gha-X.Y` tags MUST never move or be deleted. At promotion, the process MUST recheck evidence freshness — exact candidate SHA, fixture caller revisions, and current tag/main eligibility — before moving the floating ref. Recovery rolls the floating major back only to a retained immutable pin, only with operator authorization, and only with fixture-green evidence for that pin; no arbitrary retarget. The initializer, custom job, and publish jobs MUST NOT move cross-repo under this scheme.

#### Scenario: Shared workflow changes

- **WHEN** the template repo changes a cross-repo workflow without breaking its contract
- **THEN** a new immutable minor tag appears and the floating major advances to it, with no consumer file touched

#### Scenario: Shared workflow breaks its contract

- **WHEN** a cross-repo change breaks inputs, outputs, or behavior callers rely on
- **THEN** it ships under a new `@gha-<next-N>` major and the previous major stays valid

#### Scenario: Promotion controls fail for gate reasons

- **WHEN** the red promotion caller or a bogus-profile dispatch runs against a candidate
- **THEN** the run fails in the gate step or the leading validation step respectively, never in workflow resolution or checkout

#### Scenario: Unsupported runner rejected

- **WHEN** `platforms` contains a runner/target outside the supported mapping
- **THEN** the leading validation step fails before fan-out

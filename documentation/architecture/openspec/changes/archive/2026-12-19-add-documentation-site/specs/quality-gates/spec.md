## MODIFIED Requirements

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

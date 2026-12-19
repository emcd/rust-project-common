# template-layout

## Purpose

Copier repository layout, render scope, exclusions, and validation.

## Requirements

### Requirement: Copier root matches the Python template shape
The template repository MUST keep `copier.yaml` at the repository root. That file MUST set `_subdirectory` to `template` and `_templates_suffix` to `.jinja`. Rendered project files MUST live under `template/`. The template MUST ship the answers-file template so copies record answers for updates.

#### Scenario: Template is copied

- **WHEN** a consumer runs Copier against this repository
- **THEN** Copier reads root `copier.yaml` and renders only the `template/` tree into the consumer root

#### Scenario: Answers are recorded

- **WHEN** a consumer copies the template
- **THEN** the answers file is written into the rendered tree with all answers serialized

### Requirement: Documentation and PyO3 are absent

The rendered project MUST NOT contain a documentation tree from this template unless documentation is enabled. The template MUST NOT offer a PyO3 or Maturin extension switch. A root `README.md` is permitted and is not a documentation tree. When documentation is enabled, the template MUST render a `documentation/` starter tree holding the guide book manifest, its summary, and an index that includes the root README, plus `.auxiliary/configuration/doxite/general.toml`; starter files a consumer authors MUST be `_skip_if_exists`-protected so consumer pages are never overwritten.

#### Scenario: New project is rendered

- **WHEN** a consumer generates a project with default answers
- **THEN** the rendered tree contains no documentation directory, no doxite configuration, and no PyO3 or Maturin manifest entries

#### Scenario: Documentation enabled

- **WHEN** a consumer enables documentation
- **THEN** the rendered tree contains the `documentation/` starter tree and the doxite configuration declaring one documentation species, and re-renders never overwrite consumer-authored starter files

### Requirement: Guide home carries README and LICENSE

When documentation is enabled, the rendered guide index MUST include the root `README.md` and a rendered license chapter MUST include `LICENSE.txt`, so the published site opens with the project documents scaffolded around the generated rustdoc API tree. The starter guide index MUST link the API crate entry staged under the guide tree's `api/` subpath so the book navigates into the API documentation within the same documentation species tree; the rendered doxite configuration MUST declare exactly one documentation-role species. Source stubs MUST NOT be required to embed either file through doc macros; library and binary stubs render unchanged by this requirement. When documentation is disabled, no guide renders and nothing is included anywhere.

#### Scenario: Documentation enabled guide carries the documents

- **WHEN** a consumer enables documentation
- **THEN** the starter guide index includes the root `README.md`, the starter license chapter includes `LICENSE.txt`, and the library and binary stubs contain no file-inclusion doc macros

#### Scenario: Documentation disabled

- **WHEN** a consumer leaves documentation off
- **THEN** no guide index or license chapter renders, and the stubs are byte-identical to a documentation-free render

### Requirement: Validation renders an answer matrix instead of dogfooding

This repository MUST NOT commit a rendered dummy project. The template MUST be validated with `copiertv validate` over a fixed answer matrix: default answers, all-opt-in answers, and executable-only shape. Every render MUST satisfy the specs in this change. Each variant file MUST set every answer explicitly, because the validator renders the template directory directly and question defaults do not apply.

#### Scenario: Answer matrix renders cleanly

- **WHEN** a maintainer renders the fixed answer matrix against the working tree
- **THEN** every render completes and each rendered tree satisfies these specs

#### Scenario: No dummy project is committed

- **WHEN** a maintainer validates the template
- **THEN** no rendered project is committed to this repository

### Requirement: Root README is rendered

The template MUST render a root `README.md` in every project with a title, CI status and license badges, a usage stub, and a license line. The template MUST ask for a GitHub repository owner defaulting to `emcd`. The CI status badge MUST target `https://github.com/<owner>/<project>/actions/workflows/tester.yaml` and the license badge MUST derive from the answered license. When publication is enabled, crates.io version and docs.rs badges MUST also render. The `## Installation 📦` section MUST render only when publication is enabled: registry install notes for the selected components. Section headers MUST carry emoji markers, including Installation, Usage, Contribution, and the project catalog. An `Additional Indicia` section MUST carry last-commit, Copier, pre-commit, and Rust language badges, plus a crates.io downloads badge when publication is enabled. A `Contribution` section MUST link the code of conduct and the contribution guide on the floating documentation-common `v1` line, never bare versions, plus the issue tracker and pull requests derived from the answered GitHub owner and project name. An `Other Projects by This Author 🌟` section MUST render a fixed project map through a generic loop that skips the entry matching the answered project name and shows PyPI and crates.io store links only when the entry defines them, with no per-consumer conditionals. Catalog repository links MUST target the canonical `emcd` owner regardless of the answered owner; answered owner applies only to the consumer's own badges, issue tracker, and pull requests.

#### Scenario: Default project README

- **WHEN** a consumer generates a project with default answers
- **THEN** root `README.md` exists with title, CI status and license badges, usage stub, additional indicia, contribution links with issue tracker and pull requests, and license line, and no Installation section and no crates.io badges for the project itself (catalog store links render independently of publication)

#### Scenario: Custom GitHub owner

- **WHEN** a consumer answers a GitHub owner other than the default
- **THEN** the CI status badge targets that owner's repository URL and the catalog repository links still target the canonical `emcd` owner

#### Scenario: Publication enabled README

- **WHEN** a consumer enables publication
- **THEN** root `README.md` additionally carries crates.io version and docs.rs badges plus an Installation 📦 section with registry install notes

#### Scenario: Catalog skips the current project

- **WHEN** a consumer renders the template with a project name matching a catalog key
- **THEN** the project catalog omits the entry matching that name and renders all other entries with their store links and blurbs

#### Scenario: Catalog links stay canonical

- **WHEN** a consumer renders the template with a GitHub owner other than the default
- **THEN** every catalog repository link targets the canonical `emcd` owner while the consumer badges, issue tracker, and pull requests use the answered owner

#### Scenario: Indicia stay Rust-native

- **WHEN** a consumer renders the template
- **THEN** the indicia section carries only last-commit, Copier, pre-commit, and Rust badges (plus downloads when publication is enabled) and no Python-tool badges

### Requirement: EditorConfig is rendered
The template MUST render a root `.editorconfig` in every project with fleet whitespace rules: utf-8, lf endings, 4-space indent, final newline, trimmed trailing whitespace, 79-col limit for Markdown and Rust sources, indent 2 for TOML and YAML.

#### Scenario: Project is rendered

- **WHEN** a consumer generates a project
- **THEN** root `.editorconfig` exists with the fleet rules

### Requirement: Copy and update banners are shown
After a successful copy or update, Copier MUST print a banner pointing at the template application guide, so the reconcile discipline is surfaced at the moment of use. Quiet runs are excepted.

#### Scenario: Copy finishes

- **WHEN** a consumer copies the template and the run is not quiet
- **THEN** the banner names the application guide with its repository URL

#### Scenario: Update finishes

- **WHEN** a consumer updates the template and the run is not quiet
- **THEN** the banner names the application guide with its repository URL

### Requirement: Root CHANGELOG starter is rendered

The template MUST render a root `CHANGELOG.md` in every project with the Keep-a-Changelog header and an empty `## [Unreleased]` section, and MUST list `CHANGELOG.md` in `_skip_if_exists` so later copies and updates never overwrite or merge consumer release history. The starter MUST NOT seed any version entry.

#### Scenario: Project is rendered

- **WHEN** a consumer generates a project
- **THEN** root `CHANGELOG.md` exists with the Keep-a-Changelog header and an `Unreleased` section and no version entries

#### Scenario: Consumer keeps release history

- **WHEN** a consumer writes release entries and then runs `copier update`
- **THEN** the consumer's `CHANGELOG.md` is preserved byte-identical

### Requirement: Auxiliary gitignore is rendered
The template MUST render a root-relative `.auxiliary/.gitignore` in every project ignoring `/scribbles/` and `/temporary/`, with a comment pointing at the agent instructions for the current conventions.

#### Scenario: Project is rendered

- **WHEN** a consumer generates a project
- **THEN** `.auxiliary/.gitignore` exists and ignores the scratch directories

### Requirement: Apply guide states the hermetic shared-baseline rule
The application guide MUST document that shared gates are hermetic: consumer suites MUST pass under the shared gates with no ambient tools or services, and suites needing environment MUST move under an explicit non-default Cargo feature exercised in the consumer-owned custom gates, which provision the pinned dependency and fail if it is absent or the expected suite did not run. This covers the with-defaults shared doctest gates as well as the no-default-features nextest gates. The guide MUST record that the feature is opt-in for developer commands but not optional for merge/release where it proves a supported contract, that defaults need explicit validation where the minimal-feature jobs leave coverage gaps, and that the live feature MUST NOT be transitively enabled by ordinary product features.

#### Scenario: Consumer with an environmental suite reads the guide
- **WHEN** a consumer with tests needing ambient tools or services follows the application guide
- **THEN** the guide directs them to gate those tests behind an explicit non-default feature run in their custom gates, not in the shared gates

#### Scenario: Guide lists no exemption path
- **WHEN** a consumer looks for a way to excuse an environmental suite from the shared gates
- **THEN** the guide offers none: the suite is either hermetic or feature-gated into custom gates

#### Scenario: With-defaults doctests are in scope
- **WHEN** a consumer's doctests need ambient tools or services
- **THEN** the guide directs them to the same feature-gate treatment even though doctest gates run with defaults

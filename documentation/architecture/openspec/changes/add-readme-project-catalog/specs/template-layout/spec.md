## MODIFIED Requirements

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

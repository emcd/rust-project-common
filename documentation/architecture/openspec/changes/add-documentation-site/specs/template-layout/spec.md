## MODIFIED Requirements

### Requirement: Documentation and PyO3 are absent

The rendered project MUST NOT contain a documentation tree from this template unless documentation is enabled. The template MUST NOT offer a PyO3 or Maturin extension switch. A root `README.md` is permitted and is not a documentation tree. When documentation is enabled, the template MUST render a `documentation/` starter tree holding the guide book manifest, its summary, and an index that includes the root README, plus `.auxiliary/configuration/doxite/general.toml`; starter files a consumer authors MUST be `_skip_if_exists`-protected so consumer pages are never overwritten.

#### Scenario: New project is rendered

- **WHEN** a consumer generates a project with default answers
- **THEN** the rendered tree contains no documentation directory, no doxite configuration, and no PyO3 or Maturin manifest entries

#### Scenario: Documentation enabled

- **WHEN** a consumer enables documentation
- **THEN** the rendered tree contains the `documentation/` starter tree and the doxite configuration declaring one documentation species, and re-renders never overwrite consumer-authored starter files

## ADDED Requirements

### Requirement: Guide home carries README and LICENSE

When documentation is enabled, the rendered guide index MUST include the root `README.md` and a rendered license chapter MUST include `LICENSE.txt`, so the published site opens with the project documents scaffolded around the generated rustdoc API tree. The starter guide index MUST link the API crate entry staged under the guide tree's `api/` subpath so the book navigates into the API documentation within the same documentation species tree; the rendered doxite configuration MUST declare exactly one documentation-role species. Source stubs MUST NOT be required to embed either file through doc macros; library and binary stubs render unchanged by this requirement. When documentation is disabled, no guide renders and nothing is included anywhere.

#### Scenario: Documentation enabled guide carries the documents

- **WHEN** a consumer enables documentation
- **THEN** the starter guide index includes the root `README.md`, the starter license chapter includes `LICENSE.txt`, and the library and binary stubs contain no file-inclusion doc macros

#### Scenario: Documentation disabled

- **WHEN** a consumer leaves documentation off
- **THEN** no guide index or license chapter renders, and the stubs are byte-identical to a documentation-free render

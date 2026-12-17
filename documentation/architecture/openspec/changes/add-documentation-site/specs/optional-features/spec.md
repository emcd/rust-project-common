## ADDED Requirements

### Requirement: Documentation site is a separate opt-in

The template MUST offer documentation publishing as a boolean answer defaulting off, MUST NOT imply it from publication, custom CI, or any other opt-in, and MUST NOT render documentation jobs, the `documentation/` starter tree, or doxite configuration when it is off. When enabled, the tester MUST build and preview the assembled site as an artifact without publishing, and the releaser MUST publish only on matching `v[0-9]+.*` tag refs with the `dry-run` input disabled (a guard step MUST fail visibly for a dispatched tag that does not match `v[0-9]+[.].*` - a literal dot after the digits - including manual dispatch, covering both invalid classes: no literal dot and no `v<digits>.` form), by building the species trees in a read-only credentials-off build job under the same release gates, transferring only this run's static species to a fresh publisher that MUST NOT execute consumer builds, tests, or preprocessors, MUST run its tag-pattern guard before its credentialed checkout, MUST extract the selected same-run artifact by name (native same-run download, no REST token or run-id override) into an isolated destination outside the credentialed checkout, MUST positively validate the expected species roots and permitted file types/paths there before staging only the accepted species directories into the doxite input locations, and MUST NOT let artifact content reach the reviewed release configuration, templates, workflow, or Git metadata (only the checked-out tagged config is used), archives history through pinned doxite production mode with the release tag passed through the environment (never interpolated into shell source), and deploys the complete assembled tree through the GitHub Pages artifact deployment; the `publication` branch MUST retain the doxite archive history and MUST NOT be the serving source. Tool installation MUST be mapped per job: the tester documentation job MUST install mdBook (exact version, `cargo install --locked`) and doxite (through the pinned `setup-doxite` composite action, immutable action ref plus exact version input, attestation-verified); the releaser build job MUST install mdBook by the same pin and MUST NOT install doxite; the releaser publisher MUST install doxite by the same action pin and MUST NOT run Cargo installs. Copiertv MUST assert pin agreement only where a tool is used and MUST assert those absences. Publishing MUST NOT require a long-lived token beyond the workflow's confined publisher grants (`contents: write` on the fresh `publish-docs` publisher alongside the existing `publish-github` grant, `pages: write` and `id-token: write` for the deployment, persisted checkout credentials confined to `publish-docs` as the sole exception, with every consumer-code-executing job credentials-off), and the template MUST document setting the GitHub Pages source to GitHub Actions as a consumer repository prerequisite. A documentation publish failure MUST NOT block crate or binary publication.

#### Scenario: Documentation left off

- **WHEN** a consumer accepts the defaults
- **THEN** the rendered workflows contain no documentation, build-docs, or publish-docs job, and no `documentation/` starter or doxite configuration renders

#### Scenario: Documentation preview on pull request

- **WHEN** a consumer with documentation enabled opens a pull request
- **THEN** the tester documentation job assembles the site and uploads it as an artifact, and nothing publishes

#### Scenario: Documentation publishes on release tag

- **WHEN** a consumer with documentation enabled pushes a `vX.Y.Z` tag with dry-run disabled
- **THEN** the build-docs job uploads the static species, the fresh publish-docs publisher (executing no consumer builds or tests) archives the version to the `publication` branch and deploys the complete versioned tree to GitHub Pages, a manual dry-run dispatch publishes nothing, and a dispatch from either invalid tag class (no literal dot, e.g. `v1`; or no `v<digits>.` form, e.g. `nightly`) fails the guard visibly and neither archives nor deploys

#### Scenario: Documentation failure does not block crates

- **WHEN** the documentation publish fails on a release tag
- **THEN** crate and binary publication still proceed on their own predicates, and the failure is visible in the build-docs or publish-docs job

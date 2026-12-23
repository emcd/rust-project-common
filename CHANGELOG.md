# Changelog

All notable changes to this template are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project follows [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.14.0] - 2026-12-23

### Added

- Shared fixup guard as the first local pre-push hook in every render: the
  `git-hooks-common` v1.0.0 checker is vendored byte-identically (SHA-256
  pinned in validation) and refuses presented protected-branch updates
  introducing `fixup!`, `squash!`, or `amend!` subjects, with
  first-presented-update limits documented in the consumer guide.
- New `platform_exclusions` answer (default `[macos:x86_64]`): the
  initializer emits the selected OS/CPU pairs minus excluded pairs, and
  fails visibly when a selected operating system would emit no cells.
- A top-level project README describing the template, its installation and
  update flow, and the author project catalog.

### Changed

- Consumer README alignment: canonical section order (including the Usage
  lightbulb heading) and refreshed project catalog entries.
- README renders now separate the project description from the primary
  badges by a blank line (whitespace-strip bug fix, pinned in validation).

### Removed

- The macOS x86_64 default matrix cell. macOS cells are arm64-only under
  the default exclusions; Linux/Windows x86_64 cells are unchanged, and
  the shared tester is unchanged (`gha-1` compatible). The last
  Intel-carrying template release is 0.13.0. Setting
  `platform_exclusions` to `[]` restores native Intel QA and binary
  builds. See the consumer guide's macOS Intel announcement for the
  publisher asset consequence and migration guidance.

## [0.13.0] - 2026-12-19

### Added

- Opt-in doxite documentation publishing (`enable_documentation`): mdBook
  guide with generated rustdoc staged under `api/`, tester documentation
  job, and read-only build / fresh publish-docs releaser jobs.

## [0.12.0] - 2026-12-15

### Added

- Cross-repo shared tester `@gha-1.1` with thin caller workflows and
  custom tester/releaser jobs.

## ADDED Requirements

### Requirement: Published crates include data resources

The template MUST list `data/**` in `package.include` (both the workspace-inherited and the standalone list), alongside the existing entries. Top-level `data/` is the per-crate compile-time-resources convention: files consumed at build time such as templates embedded with `include_str!`. The glob is harmless when no `data/` directory exists.

#### Scenario: Data resources ship in the package

- **WHEN** a consumer with a top-level `data/` directory runs `cargo package`
- **THEN** the packaged crate contains the `data/` files and builds from the packaged tree

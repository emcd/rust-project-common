## Why

The Rust template README is a stub next to the Python template's richer front page: emoji section headers, an Additional Indicia badge row, and a data-driven Other Projects catalog that cross-links the author's projects with per-project store links. Consumers of the Rust template get none of that. Port the Python structure to Markdown so both templates present the same project front page, reusing the exact project map and the generic loop with self-exclusion rather than inventing a new mechanism.

## What Changes

- `template/README.md.jinja` gains: emoji section headers (direct ports where sections correspond: Installation, Contribution, Other Projects); an `Additional Indicia` section (renamed from `Additional Badges`) carrying the portable badges (last-commit, Copier, pre-commit) plus a Rust language badge, keeping the conditional crates.io downloads badge; and an `Other Projects by This Author` section rendering a JSON project map through a generic loop that skips the current `project_name` and shows PyPI and crates.io links only when the entry defines them. Catalog repository links target the canonical `emcd` owner; answered `gh_owner` applies only to the consumer's own badges, tracker, and pulls.
- The project map ports the Python template's ten entries verbatim (keys, store names, blurbs), converting RST inline literals to Markdown. The emoji-led blurb is the mascot slot; no new per-entry fields.
- No new Copier questions, no new data files, no gate or workflow changes. Docs-content only.

## Capabilities

### New Capabilities

- None.

### Modified Capabilities

- `template-layout`: one MODIFIED docs-content requirement pinning the README text (emoji headers, indicia section and badge set, catalog loop with self-exclusion). No behavior changes.

## Impact

- `template/README.md.jinja` plus one `template-layout` spec delta.
- Readers: all Rust consumers on next update; edited READMEs reconcile per the apply guide with project-owned text winning. Reviewers hold the blurb map correct at review time.
- No CI, workflow, template-render (beyond README text), or gate-behavior changes.

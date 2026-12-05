## Context

`template/README.rst.jinja` in python-project-common renders four front-page structures this template lacks: emoji section headers, an Additional Indicia badge row, and an Other Projects catalog driven by an inline JSON map (`my_projects_json` parsed with `from_json`) looped with `if repo_name != project_name` self-exclusion and conditional PyPI/crates.io store links. The Rust `template/README.md.jinja` has plain headers, an `Additional Badges` section (last-commit, Copier, pre-commit, conditional downloads), and no catalog. The copiertv answer matrix (default, maximum, executable-only) renders every variant, so the port must hold under all three.

## Goals / Non-Goals

**Goals:**

- Reach README parity with the Python template's front page using its mechanism, not a new one: same ten projects, same generic loop with self-exclusion, same conditional store links.
- Keep the badge row honest for Rust: portable badges stay, Python-tool badges go, one Rust language badge joins, existing conditional downloads badge stays.
- Keep the change render-safe across all copiertv variants and `openspec validate --strict` green.

**Non-Goals:**

- No new Copier questions or data files: the map stays inline in the template, exactly as upstream.
- No per-consumer hardcoding: the loop derives everything from the map plus answered `project_name`/`gh_owner`.
- No gate, workflow, hook, or spec-normative behavior changes. The single spec delta is docs-content-only.

## Decisions

- **Port the ten Python entries verbatim** (operator direction), converting RST ``literals`` to Markdown `` `code` `` in blurbs. Entries keep both `pypi_name` and `crate_name` where the Python map defines them, and the loop keeps both conditional store links, so the same projects render correctly here.
- **Emoji-led blurb is the mascot slot** (operator-confirmed). No new field; each entry's leading emoji carries the project mascot.
- **Indicia set: last-commit, Copier, pre-commit, Rust** (operator direction: Rust-native set). Hatch has no Rust equivalent; Pyright/Ruff map to no official badges, so they are dropped rather than faked with custom strings. The conditional crates.io downloads badge stays where it is. Docs.rs/crates.io version badges already render at the top under publication and are not duplicated.
- **Rename `Additional Badges` to `Additional Indicia`** to match upstream's section name, keeping badge order (last-commit, Copier, pre-commit, Rust, conditional downloads).
- **Emoji headers**: direct ports where sections correspond (Installation 📦, Contribution 🤝, Other Projects 🌟); Usage and License gain matching emoji (🚀, 📄) since the todo calls for emoji headers and Markdown has no upstream counterpart for those sections.
- **Self-exclusion via answered `project_name`** (`if repo_name != project_name`), exactly as upstream. Rendering the template for a catalog key (e.g. `agentmux`) omits its own entry without special cases. The three stock copiertv renders use `validate-*` names that are not catalog keys, so self-exclusion is additionally covered by targeted renders (see tasks).
- **Canonical `emcd` catalog links.** The catalog is a fixed author map, so its repository links MUST target `https://github.com/emcd/<repo>` regardless of the answered owner; otherwise a consumer rendering with `gh_owner: acme` would link `acme/agentmux`. Answered `gh_owner` stays on the consumer's own badges, issue tracker, and pull requests. Targeted render coverage asserts both directions plus 10/9 entry counts and conditional store links.

## Risks / Trade-offs

- [Risk] Blurb map rots as projects publish or rename → Mitigation: map review is part of template review; entries are data, one line each, and the loop never needs structural edits.
- [Risk] A project without either store name renders a bare GitHub link → Mitigation: accepted; the loop already handles that shape (link plus blurb), same as upstream.
- [Risk] Markdown link syntax inside Jinja conditionals breaks a render variant → Mitigation: copiertv renders all three answer variants in CI; the task requires all-variants green before review.

## Migration Plan

Template-only text change. Consumers pick it up on the next `copier update` as README text. `README.md` is not in `_skip_if_exists`, so edited consumer READMEs reconcile through the normal apply-guide flow: 3-way merge with inline markers on overlap, project-owned text winning per Principle 1, resolved before committing. No revert beyond revert.

## Open Questions

- None. Review route is Tier-1 (operator direction); implementation waits for proposal approval.

## 1. Template packaging

- [ ] 1.1 Add `data/**` to both `package.include` lists in `template/Cargo.toml.jinja`
- [ ] 1.2 Drop `--no-verify` from the releaser package step so the packaged crate builds before publishers run
- [ ] 1.3 Run copiertv all variants + openspec strict green

## 2. Validation and review

- [ ] 2.1 Rendered and built evidence on all variants (include lists carry the glob; package command has no bypass) plus fixture proof: actual `cargo package --locked` positive builds for standalone and workspace-inherited resource fixtures, a missing-glob negative that fails at `include_str!` inside the extracted crate, and copiertv assertions pinning the exact package command with preserved dependency wiring

## 1. Template hook stages

- [x] 1.1 Add the `pre-push` stage to the fast hooks, the `pre-merge-commit` stage to the release hooks, and both integration stages to the opt-in deny audit in `template/.auxiliary/configuration/pre-commit.yaml.jinja` (fuzz/bench stay push-only)
- [x] 1.2 Add the copiertv pairing assertion pinning exact eligible hook IDs per shape (fast plus release plus deny-when-enabled, doctests only with library) and the push-only fuzz/bench exceptions, asserting each stage equals the eligible set, plus the guide handoff rule for shared local integration refs
- [x] 1.3 Run copiertv all variants + openspec strict green

## 2. Validation and review

- [x] 2.1 Fixture evidence: a green control plus a release-only integration failure that passes fast/`pre-commit` and reaches release nextest on both paths, through real installed dispatch (merge commit and push to a local bare remote with full selection, compared against ordinary pre-commit on the same tree); the rendered hook stages match the paired sets on all variants

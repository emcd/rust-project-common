import pathlib

p = pathlib.Path(
    "/home/me/src/rust-project-common/documentation/architecture/openspec/changes/xrepo-shared-workflows/design.md"
)
s = p.read_text()

EDITS = [
    (
        "MUST declare exactly two inputs — `platforms` (JSON array of {os, cpu, runner, target} objects, bound from the initializer's `platforms` output) and `cargo-profile` (string; the caller passes `dev` or `release` and the callee validates it) — when it is called",
        "MUST declare at least the two typed inputs — `platforms` (string carrying a JSON-encoded array of {os, cpu, runner, target} objects, bound from the initializer's `platforms` output) and `cargo-profile` (string; the caller passes `dev` or `release` and the callee validates it) — when it is called; any additional callee inputs MUST be non-required (have defaults)",
    ),
    (
        "MUST declare the same two inputs, and the template's `custom-release` job passes them the same way, with publish and binary jobs waiting on it.",
        "MUST declare the same two typed inputs, and the template's `custom-release` job passes them the same way with explicit `contents: read`, no secrets, and no `has-library`, with publish and binary jobs waiting on it.",
    ),
    (
        "The template's custom callers use job-level `uses:` with explicit `contents: read` and no secrets; consumer callees run under that token.",
        "The template's custom callers use job-level `uses:` with explicit `contents: read`, no secrets, and no `has-library` on either call; consumer callees run under that token.",
    ),
    (
        '- [Hygiene checks need a home without pre-commit in CI] → A dedicated `hygiene` job runs the file-hygiene hook IDs via the pre-commit runner (checkout, rustfmt/fmt config not needed — just the hook set). This is the single sanctioned exception to "no pre-commit in CI": the alternative is reimplementing six file checks as shell, which is worse in every dimension. Hook IDs are enumerated explicitly in the call so the job stays legible.',
        '- [Hygiene checks need a home without pre-commit in CI] → A dedicated `hygiene` job runs the file-hygiene hook IDs via a pinned pre-commit tool: one `pre-commit run <id>` invocation per ID taken from the template\'s own pre-commit config (single source of truth, not a parallel list), with the rendered config path, `--hook-stage pre-commit`, and `--all-files`, failing on any invocation failure (unknown ID, hook failure, or fixer rewrite). This is the single sanctioned exception to "no pre-commit in CI" wherever that rule is stated: the alternative is reimplementing file checks as shell, which is worse in every dimension.',
    ),
    (
        "No `if:` guards anywhere in the shared or generated paths, so there is no skipped state to misread as green — except the umbrella's deliberate `if: always()`, which exists precisely to convert skips into inspected results. The hygiene job is unconditional.",
        "No `if:` guards on any mandatory gate job in the shared or generated paths — publication predicates keep theirs — so no job is ever present-but-skipped. Failure or cancellation upstream can still skip downstream jobs; the umbrella's deliberate `if: always()` exists precisely to convert those skips into inspected results: `final-gate` fails unless every needed result is `success`. The hygiene job is unconditional.",
    ),
    (
        "they are preserved byte-identical by `_skip_if_exists`; migration (add the declared inputs) is an explicit consumer task at re-pin, announced with the change, not a silent failure at 2 AM.",
        "they are preserved byte-identical by `_skip_if_exists`; migration (add the declared inputs) is an explicit consumer task at re-pin, announced with the change, not a silent failure at 2 AM. Copier rewrites rendered callers, but consumer-owned files that read `needs.initialize.outputs.cells` are not rewritten; their owners MUST rebind to `needs.initialize.outputs.platforms` by hand at re-pin.",
    ),
    (
        "Template CI plus required checks on this repo are the pre-merge gate for shared changes. Before any tag moves, a fixture workflow in this repo calls the candidate file at the exact candidate commit and must pass; the floating major never advances on an unexecuted candidate.",
        "Template CI plus required checks on this repo are the pre-merge gate for shared changes. Before any tag moves, a fixture workflow in this repo (`fixture--promotion.yaml`) calls the literal hosted ref `emcd/rust-project-common/.github/workflows/xrepo--tester.yaml@<candidate-sha>` against representative fixture crates staged at `fixtures/promotion/` in this repo (one library-bearing, one binary-only, covering both `has-library` branches): dev and release profiles, a passing control, an invalid-profile rejection, and a failing-gate control. The floating major never advances on an unexecuted or red candidate; first tag and all moves remain operator-owned.",
    ),
    (
        "No releaser umbrella: tag-triggered runs are not PR-required checks, so the release chain relies on needs edges instead of a verdict job — package runs on every release-gates invocation regardless of dry-run or publication flags, and publish plus binary packaging wait on the full needs set (release gates, package, and custom-release when rendered).",
        "No releaser umbrella: tag-triggered runs are not PR-required checks, so the release chain relies on needs edges instead of a verdict job — release gates feed a per-platform `package` job that runs regardless of custom CI, dry-run, or publication flags, and `publish-crates-io` plus `build-binaries` wait on the full needs set (whole-`platforms` release success, `package` success, and `custom-release` success when rendered) while keeping tag/dry-run/publication predicates and credential protections; `publish-github` follows transitively via `build-binaries`.",
    ),
]

for old, new in EDITS:
    n = s.count(old)
    assert n == 1, f"design: {old[:60]!r} found {n}x"
    s = s.replace(old, new)
p.write_text(s)
print(f"design.md: {len(EDITS)} applied")

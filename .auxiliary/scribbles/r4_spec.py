import pathlib

p = pathlib.Path(
    "/home/me/src/rust-project-common/documentation/architecture/openspec/changes/xrepo-shared-workflows/specs/quality-gates/spec.md"
)
s = p.read_text()

EDITS = [
    (
        "When the consumer enables custom release CI under the same single answer,",
        "The releaser MUST render exactly one local `package` job per selected platform that runs regardless of custom CI, dry-run mode, and publication flags. `publish-crates-io` and `build-binaries` MUST wait on whole-`platforms` release-gate success and `package` success, plus `custom-release` success whenever rendered; the publishers keep their existing tag, dry-run, and publication predicates and their credential and attestation protections unchanged. When the consumer enables custom release CI under the same single answer,",
    ),
    (
        "`publish-crates-io` and `build-binaries` MUST wait on it alongside the release gates and package, and `publish-github` MUST wait on those in turn.",
        "`publish-crates-io` and `build-binaries` MUST additionally wait on it; `publish-github` MUST wait transitively via `build-binaries`.",
    ),
    (
        "The same stub, omission, no-hiding, and no-secrets rules apply.",
        "The same stub, omission, no-hiding, no-secrets, and no-`has-library` rules apply; both job-level `uses:` calls MUST carry explicit `contents: read` and no secrets.",
    ),
    (
        "- **WHEN** branch protection requires the tester or releaser to pass",
        "- **WHEN** branch protection requires the tester to pass",
    ),
    (
        "the shared release gate runs the release build, release tests, and release doctests alongside the dev gate",
        "the shared release gate runs the release build, release tests, and release doctests when `has-library`, alongside the dev gate",
    ),
    (
        "Rendered callers MUST pin the floating major by default. The initializer, custom job, and publish jobs MUST NOT move cross-repo under this scheme.",
        "Rendered callers MUST pin the floating major by default. The floating major MUST NOT advance to a candidate unless the fixture workflow calling that candidate at its exact commit is green. The initializer, custom job, and publish jobs MUST NOT move cross-repo under this scheme.",
    ),
    (
        "The custom call MUST pass `platforms` and `cargo-profile` and MUST NOT pass `has-library`, which the shared call requires but the custom contract omits; fan-out happens inside the called workflow in both cases, and the caller never fans out.",
        "The custom call MUST pass exactly the two typed inputs — `platforms` (string carrying a JSON-encoded array) and `cargo-profile` (string) — and MUST NOT pass `has-library`, which the shared call requires but the custom contract omits; the callee MAY declare additional non-required inputs with defaults. Fan-out happens inside the called workflow in both cases, and the caller never fans out.",
    ),
]

for old, new in EDITS:
    n = s.count(old)
    assert n == 1, f"spec: {old[:60]!r} found {n}x"
    s = s.replace(old, new)
p.write_text(s)
print(f"spec.md: {len(EDITS)} applied")

import pathlib

p = pathlib.Path(
    "/home/me/src/rust-project-common/documentation/architecture/openspec/changes/xrepo-shared-workflows/specs/quality-gates/spec.md"
)
s = p.read_text()

EDITS = [
    (
        "MUST pin its tool dependencies, and MUST install project hook dependencies before the gate.",
        "MUST pin its tool dependencies, and MUST install project hook dependencies before the gate. All cross-repo `uses:` calls MUST declare explicit `permissions: contents: read` or less; the shared callee MUST require no more than `contents: read` and accept no secrets. Local `package` and `hygiene` jobs MUST run with least-privilege permissions and set `persist-credentials: false` on checkouts that never push; write and OIDC privileges stay confined to the existing local publisher jobs, and no permissions block relies on consumer repo defaults. The tester MUST trigger on `pull_request`, never on privileged `pull_request_target` execution of PR code.",
    ),
    (
        "MUST reject unknown profiles in a leading validation step",
        "MUST reject unknown profiles and any `platforms` entry outside the supported runner/target mapping in a leading validation step, and MUST NOT interpolate input values into shell source",
    ),
    (
        "and that stub MUST fail loudly with implementation instructions rather than pass.",
        "and that stub MUST fail loudly with implementation instructions rather than pass. The stub MUST declare the required inputs and an explicit `permissions: contents: read` block as its starting point.",
    ),
    (
        "`publish-github` MUST wait transitively via `build-binaries`.",
        "`publish-github` MUST wait transitively via `build-binaries`, unconditionally whenever that publisher exists.",
    ),
    (
        "Controls MUST fail for their intended validator/gate reason, never for workflow-resolution or checkout errors.",
        "Controls MUST fail for their intended validator/gate reason, never for workflow-resolution or checkout errors. Tag creation, update, and deletion for shared-workflow refs and floating majors MUST be restricted to the operator-owned promotion process, and published immutable `@gha-X.Y` tags MUST never move or be deleted. At promotion, the process MUST recheck evidence freshness — exact candidate SHA, fixture caller revisions, and current tag/main eligibility — before moving the floating ref. Recovery rolls the floating major back only to a retained immutable pin, only with operator authorization, and only with fixture-green evidence for that pin; no arbitrary retarget.",
    ),
    (
        "never in workflow resolution or checkout",
        "never in workflow resolution or checkout\n\n#### Scenario: Unsupported runner rejected\n\n- **WHEN** `platforms` contains a runner/target outside the supported mapping\n- **THEN** the leading validation step fails before fan-out",
    ),
]

for old, new in EDITS:
    n = s.count(old)
    assert n == 1, f"spec: {old[:60]!r} found {n}x"
    s = s.replace(old, new)
p.write_text(s)
print(f"spec.md: {len(EDITS)} applied")

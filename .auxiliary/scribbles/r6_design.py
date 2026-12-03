import pathlib

p = pathlib.Path(
    "/home/me/src/rust-project-common/documentation/architecture/openspec/changes/xrepo-shared-workflows/design.md"
)
s = p.read_text()

EDITS = [
    (
        "This is what makes either required-checks path (settings app or per-repo API) maintainable, and the tester verdict is valuable even if neither path is ever built, because humans reading checks see one verdict per PR.",
        "This is what makes either required-checks path (settings app or per-repo API) maintainable, and the tester verdict is valuable even if neither path is ever built, because humans reading checks see one verdict per PR.\n\n### 8. Least-privilege execution authority\n\nEvery cross-repo `uses:` call (dev, release, release-gates, custom, custom-release) declares explicit `permissions: contents: read` or less; the shared callee requires no more than `contents: read`, accepts no secrets, and receives the caller token through downgrade-only inheritance. Local `package` and `hygiene` jobs run least-privilege, and checkouts that never push set `persist-credentials: false`. Write and OIDC privileges stay confined to the existing local publisher jobs; nothing else gains them. The template sets every permissions block explicitly and never relies on consumer repo-default token permissions. The tester triggers on `pull_request`, never on privileged `pull_request_target` execution of PR code. `platforms` entries are validated against the supported GitHub-hosted runner/target mapping pinned alongside the shared workflow (initializer tables and callee allowlist MUST agree) before fan-out, and input values travel via `env:`, never interpolated into shell source.",
    ),
    (
        "The floating major never advances on unexecuted or unexpected-verdict candidates; first tag and all moves remain operator-owned.",
        "The floating major never advances on unexecuted or unexpected-verdict candidates; first tag and all moves remain operator-owned. Shared workflow files change only through reviewed commits, and tags move only through the operator-owned promotion process with tag creation, update, and deletion restricted to it. Published immutable tags never move. Promotion rechecks evidence freshness (exact candidate SHA, fixture caller revisions, current tag/main eligibility) so stale receipts cannot promote. Recovery means rolling the floating major back to a retained immutable pin: operator-authorized, fixture-green for that pin, never an arbitrary retarget.",
    ),
    (
        "re-pin already rewrites every caller, so the rename rides free.",
        "re-pin already rewrites every rendered caller; consumer-owned readers migrate by hand as specified.",
    ),
    (
        "`publish-github` follows transitively via `build-binaries`.",
        "`publish-github` follows transitively via `build-binaries`, unconditionally whenever the publisher exists.",
    ),
]

for old, new in EDITS:
    n = s.count(old)
    assert n == 1, f"design: {old[:60]!r} found {n}x"
    s = s.replace(old, new)
p.write_text(s)
print(f"design.md: {len(EDITS)} applied")

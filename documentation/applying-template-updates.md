# Applying and Updating from This Template

This guide is for agents (and humans) applying the Rust project template to a
consumer repository for the first time, or pulling template updates into an
already-consumed repository with `copier update`.

## Principles

1. **Accept structure and baselines from the template; preserve
   project-specific content.** The template owns structure, pins,
   baselines, and gates; the consumer owns content, metadata, and
   customizations. On conflict, project-owned files win: `Cargo.toml`
   metadata (version, features, test targets, include lists), `README.md`,
   `.github/workflows/*`, custom pre-commit hooks, `.gitignore`, and any
   implemented source files.
2. **Conflicts are normal and visible.** `copier update` performs a 3-way
   merge. Ordinary overlapping changes surface as inline conflict markers,
   never silent overwrites — except `_skip_if_exists` paths, which are
   preserved as-is. (With `--conflict=rej`, Copier instead leaves `.rej`
   patch fragments alongside the file; check and reconcile every fragment
   by hand.) This covers ordinary 3-way conflicts only — not flags that
   skip merging, recopying over the tree, or every consumer-ownership case.
   Resolve every marker before committing; the `check-merge-conflict`
   hook is a backstop, not the plan.
3. **Keep the template-owned core.** After reconciling per Principle 1,
   the consumer should converge on: root `rust-toolchain.toml` (channel
   equals `rust-version`), root `rustfmt.toml`, `linecheck` hook and
   config, template-owned hook definitions merged with project-owned
   custom hooks (resolve conflicts keeping both sides — never strip one
   side), CI workflows (or a conscious strip decision), and the recorded
   answers file. Project-specific CI gates that must survive updates do not
   belong inside the rendered workflows: answer `enable_custom_ci` and put
   tester gates in a consumer-authored `./.github/workflows/local--tester.yaml`
   and release gates in `./.github/workflows/local--releaser.yaml`, which the
   rendered `custom` and `custom-release` jobs call as independent gates. Both
   files declare exactly the `platforms` and `cargo-profile` inputs (no
   `has-library`: the author knows their own crate shape); the template renders
   failing-loudly protected stubs whenever they are absent, so an
   unimplemented gate reads red, never green. Existing no-input custom files
   and any consumer-owned readers of the old initializer `cells` output must
   be migrated by hand at re-pin: add the declared inputs and rebind to
   `needs.initialize.outputs.platforms`. Copier rewrites rendered callers
   only, never consumer-owned readers.
4. **Shared gates are hermetic; environmental suites live under an
   explicit feature in custom gates.** Consumer suites MUST pass under
   the shared gates with no ambient tools or services — this covers the
   with-defaults doctest gates as well as the no-default-features nextest
   gates. Suites needing environment move under an explicit non-default
   Cargo feature exercised in the consumer-owned custom gates from
   Principle 3, which provision the pinned dependency and fail if it is
   absent or the expected suite did not run. The feature makes the suite
   opt-in for a developer command, not optional for merge/release where
   it proves a supported contract: wire the flag into every executing
   gate (matrix, release, pre-push equivalents) and document the dev-seat
   default, or live coverage rots silently. Keep bare `cargo test` fast
   and hermetic; provide one documented maintainer command for full
   validation on the same invocation as the project gates. Validate
   defaults explicitly where the minimal-feature jobs leave coverage gaps,
   and gate live suites as a module or target with a visible roster
   (split mixed modules rather than gating their hermetic cases). Never
   let the live feature be transitively enabled by ordinary product
   features. Verify both legs — hermetic shared matrix and live suite
   with the pinned dependency — on the same SHA before calling a retrofit
   done. Use test results to verify that the expected cases ran;
   passing the feature flag alone is not evidence.

   Worked example: nbspec's `live-nb` feature gates its live interchange
   tests behind Unix plus the flag (fail-closed without pinned nb kept);
   hermetic tests stay in the shared gates; `local--tester` and
   `local--releaser` pass the flag per cell so eligible Unix cells run
   the live suite. The live cases are not compiled on Windows.
5. **Never hand-edit the answers file.** It is overwritten by Copier. Drive
   answers with `--data-file` on copy, plus `--skip-answered` on update,
   and copy from the remote template source (`gh:emcd/rust-project-common`),
   tracking latest (the latest release Copier selects by default — not
   necessarily master HEAD) unless a pinned `--vcs-ref` was explicitly
   requested.
   Caveat: the public mirror can lag the template's production tree — if
   the fix you need is not yet on the mirror, copy from a reachable source
   instead; `--vcs-ref` can only select refs the source already has.
6. **Populate agents only for agents-common changes.** This template renders no agent-managed paths, so a pure Rust-template copy or update never requires it (and it fails without arguments). Run `agentsmgr populate` after conflict resolution and before validating only when the change involves agents-common content — an agents-common sync, or a diff touching agent-managed files — so the final tree is what hooks and tests validate. Validating before populating in those cases tests a tree that is about to change.
7. **Install hooks; do not assume them.** Fresh clones ship sample-only
   `.git/hooks`, and every `fail_fast` gate silently no-ops until hooks
   are installed. Run `pre-commit install --config
   .auxiliary/configuration/pre-commit.yaml` (pre-commit preserves an
   existing pre-push hook as `pre-push.legacy` and chains it).
   `pre-commit --version` passing is not evidence hooks are live — resolve
   the real hooks location with `git rev-parse --git-path hooks`
   (worktrees keep a `.git` file, and `core.hooksPath` may redirect
   elsewhere), confirm an executable dispatcher exists for each required
   type (`pre-commit`, `pre-merge-commit`, `pre-push`) and points at the
   intended config, and distinguish installed dispatchers from successful
   stage execution. Do not silently bypass a custom `core.hooksPath`;
   handle or report it. The rendered `check-fixup-push` pre-push hook
   needs no legacy install step beyond this dispatcher installation;
   leave any existing `pre-push.legacy` hook (for example Git LFS, moved
   aside by `pre-commit install`) intact — the guard never uses the
   legacy slot.
8. **MSRV is a decision, not a default.** `rust-version` sets both the
   manifest floor and the toolchain pin. Confirm the intended floor with
   the project owner instead of accepting the default blindly. Pinning an
   exact patch version to dodge environment issues is a workaround, not a
   fix — fix the environment instead.
9. **Cross-repo workflows version independently of the template.** The
   shared tester lives outside the template tree and is referenced by
   floating major tag (`@gha-1`), which rendered callers pin by default;
   every shared change cuts an immutable `@gha-X.Y` tag that advances the
   float, and breaking changes start a new major series. The initial tag
   ships before any consumer renders a caller; floating tags move only
   after fixture-gated promotion, and only by the operator. Never retarget
   a float by hand, and never move or delete an immutable tag.
10. **Shared local refs advance only on checked evidence.** Merge and push
   gates enforce the same integration suite, but git mechanics still leave
   gaps: fast-forward merges run no merge hooks, and a conflict resolution
   completed as a separate commit runs only the `pre-commit` stage. A team
   sharing a local integration ref closes those gaps by hand: run the full
   suite on the checked-out resolved candidate with a non-empty selection
   before committing it, and on a fast-forward target before advancing the
   shared ref — worktree and index matching the exact candidate — or credit
   equivalent evidence naming that exact tree, the relevant settings, and
   both profiles. The manual invocation is `pre-commit run --config
   .auxiliary/configuration/pre-commit.yaml --hook-stage pre-merge-commit
   --all-files` on the exact worktree/index; a push ref range does not
   check out the ref. Waiting for push-time CI is too late once teammates
   have pulled a broken ref.

## Documentation Site (Opt-In)

Set `enable_documentation: true` in the answers file and update. The
render adds a `documentation/` mdBook starter, doxite configuration under
`.auxiliary/configuration/doxite/`, a tester `documentation` job that
previews the assembled site as the `documentation-site` artifact, and
releaser `build-docs` / `publish-docs` jobs. The guide index includes the
root `README.md` (`{{#include ../../README.md}}`) and its license chapter
includes `LICENSE.txt`; keep those inclusions working when you edit the
starter chapters (they are skip-protected). Relative links inside the
README resolve from the guide chapter's location once rendered, so
adjust consumer-relative links accordingly. The `api/` subpath of the
assembled documentation tree is reserved: generated rustdoc is staged
there at build time, so do not author guide chapters under it.

Repository prerequisites the template cannot set for you:

- Set the GitHub Pages source to **GitHub Actions**. The `publication`
  branch holds doxite archive history only and is never the serving
  source.
- Admit the intended release tags in the `github-pages` environment's
  deployment policy (tag refs matching `v<digits>.<suffix>`), or tag
  deployments will be held or rejected.
- Restrict who can create or update eligible release tags and who can
  change the releaser workflow or doxite configuration: the publisher
  trusts the checked-out tagged configuration, so tag creation and
  workflow/config changes need the same review discipline as release
  code (protected refs/rulesets, required reviews).

Trust shape: consumer code (build scripts, tests, mdBook preprocessors)
runs only in read-only, credentials-off jobs. The credentialed publisher
job runs no consumer builds or tests; it validates the transferred
static species and serves them. That controls who can act with write
authority — it does not make the served content safe by itself: the
site is consumer-built output served to browsers, so review
`documentation/` content with the same care as source code.

Versioning: each tagged publish archives the new version to the
`publication` branch and deploys the complete tree (all retained
versions plus the `stable` and `development` track aliases). A publish
queued behind a running one and then superseded is cancelled before it
reads or deploys anything; its version is omitted from the site until
you replay it by re-running the releaser dispatch for that tag with
dry-run off. Turning documentation off stops future jobs but does not
unpublish an already-deployed site; unpublish by changing the Pages
settings or deploying a corrected tree.

## First Copy Checklist

- Clean work branch, clean tree.
- Saved answers file; remote template source.
- Run the copy; review the full diff file by file.
- Restore project-owned files; keep template-owned additions.
- Install hooks (see `Install hooks; do not assume them` under Principles).
- If the change involves agent-managed files, run `agentsmgr populate`;
  then run `cargo fmt --check`, clippy, the test
  suite, linecheck, and the relevant CI workflows.
- Commit with the template ref recorded in the message.

## Update Checklist

- Clean tree. Note the template ref being updated from and to.
- Run `copier update --answers-file .auxiliary/configuration/copier-answers.yaml`; resolve all conflict markers.
- Re-run `pre-commit install --config .auxiliary/configuration/pre-commit.yaml` so any new hook types land — updates never reinstall hooks.
- If the change involves agent-managed files, run `agentsmgr populate`.
- Re-verify hooks and tests; commit.

Populate can delete: replacing a tracked coder-skills directory with a
symlink removes the directory first. Before populating, inventory and back
up project-owned skills and migrate them into the canonical tree; inspect
the populate diff and verify retained contents and links before
committing. If populate already deleted unique content, recover it from
git or a backup into the canonical tree — do not dismiss deletion as
merely layout, and do not blindly restore a legacy directory over a valid
symlink. Sync to current master first.

## Fixup Guard Hook

Generated projects consume a pre-push guard from
`emcd/git-hooks-common` at exact rev `v1.0.0` (a remote repo
block ordered after the upstream file-hygiene repos and before
the local hooks in the rendered configuration) that refuses
pushes introducing `fixup!`, `squash!`, or `amend!` commits to
`master` or `release-*` branches. Only the first update pre-commit
presents is checked: an ordinary update to an existing protected
ref whose old object is locally known checks old..new, later
updates in a multi-ref push are unexamined, and deletions are
ignored. Creations and updates whose old object is locally
missing can be unpresented, presented with a synthesized FROM/TO
range (which can revisit merged side history), or presented
root-introducing style with ref names but no FROM/TO range, in
which case the checker resolves the local ref against protected
remote-tracking history — those shapes are stated limits, not
coverage. Tags and feature/review branches are exempt, where
unsquashed stacks legitimately live until approval. The guard is
an early warning at the push boundary, not a server-side gate:
`--no-verify` bypasses it, and branch protection remains the
authoritative control. The rendered configuration requires pre-commit 4.4.0 or newer
(`minimum_pre_commit_version`): the remote manifest declares
`unsupported_script`, which older dispatchers reject at
resolution time — and resolution precedes stage filtering, so an
old dispatcher breaks even ordinary hygiene commits. When
updating to this consumption on an older dispatcher, upgrade
pre-commit first and reinstall the hooks (`pre-commit install
--config .auxiliary/configuration/pre-commit.yaml
--install-hooks`); the pinned rev is fetched uncached during
that install or on the first run at any stage, so expect a
one-time network fetch before any hook executes. The fetched
checker executes under the system `python3` (its shebang),
which must be on PATH at execution; a missing interpreter fails
the hook loudly rather than skipping the check. No installer or legacy-hook step is
involved: the regular entry always judges the presented update,
and any `pre-push.legacy` hook (such as Git LFS) stays intact.
Running the checker directly as a Git hook (raw stdin mode)
remains available from a `git-hooks-common` checkout but is not a
template-managed configuration.

## README Mascot Glyph

The `mascot_glyph` answer (default empty) prefixes the README
blurb when set: the blurb line renders as `<glyph> **<description>**`
while the Cargo `description` always stays plain text. Projects
whose README blurb already carries a hand-edited glyph and bold
pitch should converge at their next template sync instead of
keeping the hand edit: copy the saved answers file to just
outside the checkout (for example `../mascot-answers.yaml`), add
`mascot_glyph` there, and drive the update with that copy
(`copier update --answers-file .auxiliary/configuration/copier-answers.yaml --data-file ../mascot-answers.yaml --skip-answered`;
never edit the saved answers file itself). Resolve the blurb-line
conflict by taking the template-rendered line and deleting the
hand-added glyph/bold, keeping any links or scope text in the
paragraph below the pitch. The initial adoption sync can still
conflict where the pitch line meets those links, so preserve them
and review any conflict markers before committing. From then on,
description or glyph changes ride the answers file without further
blurb-line conflicts. To remove a glyph later, set the answer
empty the same way (the bold pitch remains).

## macOS Intel Cells Removed

The CI matrix no longer emits a macOS x86_64 cell by default. The
fleet default policy drops required native Intel jobs: Intel
runners are scarce and queue contention on them stalls the whole
final-gate, while Intel macOS itself is a terminal platform.
Under the fleet defaults, macOS arm64 remains required wherever
macOS is selected and Linux/Windows x86_64 cells are unchanged;
explicit exclusions can remove any pair, including macOS arm64
itself (subject to the per-OS rejection below).

Exclusions are yours to control through the `platform_exclusions`
answer, which defaults to `[macos:x86_64]`. The list replaces the
default wholesale: to keep Intel dropped while excluding another
pair, restate `macos:x86_64` alongside it. Setting the list to
`[]` restores the native Intel QA cells and Intel binary builds
for the selected pairs in full, with the runner contention back
on your project. If a selected operating system would emit no
cells under your exclusions, the initializer fails with guidance
instead of silently dropping that OS — select another CPU
architecture for it, adjust `platform_exclusions`, or drop the OS.

Executable publishers previously shipping Intel: under the
default exclusions, your next tagged release after updating no
longer carries the raw `<crate_name>-x86_64-apple-darwin` binary
asset, its `SHA256SUMS.txt` line, or its provenance subject (the
provenance bundle remains for the other assets); any excluded
pair loses its binary the same way. Identify your last
Intel-carrying tag/download before updating and state its support
status in your release notes. Already-published releases keep
their assets and links unchanged. Retaining an Intel artifact
without the native cell — a publish-only cross-build — is a
per-project path requiring its own demonstration (owner, target
build including native dependencies, architecture verification
with linkage/packaging checks, integrity gates, an explicit
Intel-runtime-untested label, and a review date); it is not a
template default.

## Build Environment Setup Hook

Projects with native or non-Rust build prerequisites (Zig, CMake,
protobuf, Xcode pinning) can provision them without editing the
template-owned tester or releaser workflows: provide a composite
action at `.github/actions/setup-build-env/action.yml` (or
`action.yaml`), owned entirely by your project. When that file
exists in the checked-out tree, the shared tester jobs, the tester
documentation job, and the releaser package/build-docs/build-binaries
jobs run it immediately after `Set Up Toolchain`; when it is absent,
those jobs skip setup entirely. Adding the file takes effect on the
next shared-tester float move even before your next template update,
so review it accordingly. Your action runs with the jobs' read-only
permissions and must be portable to every OS whose jobs it joins, and
it must not modify package source inputs (the publisher equivalence
check below can then still pass). A failing setup action fails the
job at that step.

Publishing is staged for every consumer, with or without a setup
action: the package job verifies the build on every matrix cell and
uploads each cell's crate with the workspace lockfile it used; the
deterministic producer (first emitted platform) supplies the staged
crate and lockfile that `publish-crates-io` downloads into isolation,
verifies equivalence (committed lockfile anchoring when present,
otherwise the producer's generated lockfile is authoritative for
resolution), and only then republishes from the checked-out tag
source with `cargo publish --locked --no-verify`. No consumer setup
or build-verification code runs in the credentialed publish job.

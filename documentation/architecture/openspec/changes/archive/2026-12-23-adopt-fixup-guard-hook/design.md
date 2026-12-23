## Context

The template renders a paired local hook suite (identical fast and release
gates at merge and push, with fuzz and bench as the only push-only hooks)
and a strict no-copied-scripts rule for `.git/hooks`. Autosquash discipline
currently depends on authors remembering to fold `fixup!`/`squash!`/`amend!`
commits before pushing to protected branches; nothing at the push boundary
refuses them.

The checker now exists as a released canonical payload:
`emcd/git-hooks-common` v1.0.0 carries `scripts/check-fixup-push.py`
(SHA-256 `2914f68d2a8dd4679f6348ce9176112903fd2567949abeb5631473c83a36ed75`,
mode 100755) with a 32-test canonical suite. The fleet contract for it is
first-presented-update semantics: pre-commit presents at most one push
update to configured hooks, so the guard judges that update and states its
limits (later multi-ref updates unexamined, creations synthetic or absent,
root-introducing presentations without a FROM/TO range). The legacy-slot
installer from the pilot contract is retired to migration-only material in
the canonical repo: pre-commit runs exactly one legacy hook, which Git LFS
installations also claim, so template-managed installs never use that slot.

## Goals / Non-Goals

**Goals:**

- Every rendered project refuses, at push time and before the remaining
  local push gates, a presented protected-branch update that introduces
  autosquash subjects. (The upstream file-hygiene hooks precede the local
  repo in the rendered configuration and run before the guard regardless.)
- Vendor the released checker byte-identically behind a digest pin so
  template updates propagate it through Copier like any other template file.
- Keep the legacy hook slot entirely free (Git LFS coexistence) and keep
  hook installation exclusively on the supported `pre-commit install` path.

**Non-Goals:**

- No legacy installer, chaining wrapper, or `.git/hooks` copy of any kind.
- No template answer to disable the guard, and no direct
  `.pre-commit-hooks.yaml` rev consumption in rendered projects (the
  canonical manifest serves non-template consumers; lanes vendor by digest).
- No CI twin for the guard and no shared-tester change, mirroring the
  fuzz/bench local-only precedent.
- No hook-runner restructuring; the guard is one more ordinary local hook.

## Decisions

- **Vendor, pinned by digest.** The checker is copied verbatim from the
  v1.0.0 tag into `template/.auxiliary/scripts/` and copiertv asserts the
  rendered file's SHA-256 equals the canonical pin for every variant. A
  future canonical bump lands as a deliberate template change updating
  vendored bytes, the pin, and the spec digest together; there is no
  runtime fetch, keeping consumer trees hermetic and reviews diff-visible.
- **First local hook, pre-push only.** The guard runs before clippy and the
  other remaining local hooks at the push stage so a refusal costs seconds,
  not a full local gate cycle; the upstream file-hygiene hooks precede the
  local repo and still run first. Its full stanza semantics
  (`language: system`, `always_run: true`, `pass_filenames: false`,
  `fail_fast: true`) are pinned, so an empty fixup commit with zero changed
  paths still runs the guard and stops the remaining local gates. It joins
  fuzz and bench as a pinned push-only exception to the paired suite; the
  merge stage is untouched because the presentation semantics the guard
  judges exist only at push. The copiertv pairing assertion is widened by
  exactly this one exception, and the guard joins the no-CI-twin exclusion
  set beside fuzz, bench, and cargo-deny.
- **Unconditional render.** No answer gates the guard: autosquash
  discipline applies to libraries and executables alike, and an opt-out
  would silently reopen the incident class the guard exists to close.
- **Semantics stated, not smoothed over.** The guide and the spec carry the
  first-presented limits verbatim from the canonical contract. Template
  validation proves the pin and wiring on every render; behavioral
  evidence comes from the canonical suite at the pinned release plus a
  disposable real Git push through the rendered wiring (Git LFS legacy
  preserved and exercised, protected empty fixup refused before a
  downstream witness hook, clean update allowed).

## Risks / Trade-offs

- Multi-ref pushes whose protected fixup update is not presented first
  escape the guard. Accepted contract: the guard is an early warning at
  the push boundary, `--no-verify` bypasses it, and repository-side
  enforcement remains authoritative.
- The digest pin couples template updates to canonical releases: a checker
  fix upstream does not reach consumers until a template change bumps the
  vendored bytes and pin. That deliberateness is the point — consumers
  receive hook changes only as reviewable template diffs.
- `python3` on the consumer PATH is now a push-time requirement (already
  true for the template's hook installation guidance); systems without it
  fail the hook loudly rather than silently skipping the check.

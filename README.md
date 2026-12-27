# rust-project-common

[![Tests Status](https://github.com/emcd/rust-project-common/actions/workflows/validate-template.yaml/badge.svg?branch=master&event=push)](https://github.com/emcd/rust-project-common/actions/workflows/validate-template.yaml)
[![License: Apache-2.0](https://img.shields.io/badge/License-Apache%202.0-blue.svg)](https://github.com/emcd/rust-project-common/blob/master/template/LICENSE.txt)

🦀 **A Copier template that scaffolds Rust crates with shared CI gates, paired local hooks, and opt-in publishing and documentation.**

Projects rendered from this template get thin caller workflows that delegate
testing to a versioned cross-repository tester, a pre-commit hook suite that
enforces the same gates locally on merge and push, and production-ready
defaults for packaging and publication. Consumers keep ownership of their
source and configuration through Copier's three-way update merges.

## Key Features ⭐

- Shared cross-repository tester (`@gha-1`) running minimal-feature lint and test gates on every platform cell, with default-feature dev builds and doctests
- Paired merge/push pre-commit suites that run the same dev and release gates on installed merge and push hooks (see the application guide for the fast-forward and uninstalled-hooks gaps)
- Tokenless crates.io publication through OIDC trusted publishing, with packaged-crate verification before publish
- Opt-in fuzzing, benchmarking, property testing, deny policy, and a doxite documentation site (rustdoc, guide, and coverage in one versioned tree)
- Consumer-owned files survive updates; template-owned files arrive as reviewable diffs

## Installation 📦

Render a new project from the latest release with Copier:

```bash
copier copy gh:emcd/rust-project-common my-crate
```

Pin a release explicitly when you need a reproducible starting point:

```bash
copier copy gh:emcd/rust-project-common my-crate --vcs-ref 0.14.0
```

## Usage 💡

Answer the template questions for your crate shape and optional features,
review the rendered diff file by file, and commit the recorded answers file
with your project. From then on, template updates arrive as ordinary
three-way merges you can review and commit like any other change:

```bash
copier update --answers-file .auxiliary/configuration/copier-answers.yaml --vcs-ref 0.14.0
```

Resolve any conflict markers, re-run the gates, and commit the update.
The application guide linked below walks through first-copy and update
checklists in detail.

## Documentation 📚

- [Applying and updating from this template](https://github.com/emcd/rust-project-common/blob/master/documentation/applying-template-updates.md) — first-copy and update checklists, update principles, and the opt-in documentation site
- [Live specifications](https://github.com/emcd/rust-project-common/tree/master/documentation/architecture/openspec/specs) — the normative contracts consumers render against

## Contribution 🤝

Contribution to this project is welcome! However, it must follow the [code of
conduct](https://emcd.github.io/documentation-common/v1/sphinx-html/common/conduct.html)
for the project.

Please file bug reports and feature requests in the [issue
tracker](https://github.com/emcd/rust-project-common/issues) or submit
[pull requests](https://github.com/emcd/rust-project-common/pulls) to
improve the source code or documentation.

For development guidance and standards, please see the [development
guide](https://emcd.github.io/documentation-common/v1/sphinx-html/common/contribution.html).

## Additional Indicia

[![Last Commit](https://img.shields.io/github/last-commit/emcd/rust-project-common)](https://github.com/emcd/rust-project-common/)
[![Copier](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/copier-org/copier/master/img/badge/badge-grayscale-inverted-border-orange.json)](https://github.com/copier-org/copier)
[![pre-commit](https://img.shields.io/badge/pre--commit-enabled-brightgreen?logo=pre-commit)](https://github.com/pre-commit/pre-commit)
[![Rust](https://img.shields.io/badge/language-Rust-orange?logo=rust)](https://www.rust-lang.org/)

## Other Projects by This Author 🌟

* [agentmux](https://github.com/emcd/agentmux/) ([agentmux](https://crates.io/crates/agentmux/) on crates.io)

  📡 Provides **relays for inter-agent communication** and a single pane of glass for managing multiple agent harness sessions.

* [cistella](https://github.com/emcd/cistella/) ([cistella](https://crates.io/crates/cistella/) on crates.io)

  🧺 A **sandboxing application** which **isolates agent sessions** via various technologies.

* [nb-mcp-server](https://github.com/emcd/nb-mcp-server/) ([nb-mcp-server](https://crates.io/crates/nb-mcp-server/) on crates.io)

  📓 An MCP server for `nb` notebooks offering **LLM-friendly note-taking**.

* [python-accretive](https://github.com/emcd/python-accretive/) ([accretive](https://pypi.org/project/accretive/) on PyPI)

  🌌 A Python library package which provides **accretive data structures** - collections which can grow but never shrink.

* [python-classcore](https://github.com/emcd/python-classcore/) ([classcore](https://pypi.org/project/classcore/) on PyPI)

  🏭 A Python library package which provides **foundational class factories and decorators** for providing classes with attributes immutability and concealment and other custom behaviors.

* [python-detextive](https://github.com/emcd/python-detextive/) ([detextive](https://pypi.org/project/detextive/) on PyPI)

  🕵️ A Python library which provides consolidated text detection capabilities for reliable content analysis. Offers MIME type detection, character set detection, and line separator processing.

* [python-dynadoc](https://github.com/emcd/python-dynadoc/) ([dynadoc](https://pypi.org/project/dynadoc/) on PyPI)

  📝 A Python library package which bridges the gap between **rich annotations** and **automatic documentation generation** with configurable renderers and support for reusable fragments.

* [python-falsifier](https://github.com/emcd/python-falsifier/) ([falsifier](https://pypi.org/project/falsifier/) on PyPI)

  🎭 A very simple Python library package which provides a **base class for falsey objects** - objects that evaluate to `False` in boolean contexts.

* [python-frigid](https://github.com/emcd/python-frigid/) ([frigid](https://pypi.org/project/frigid/) on PyPI)

  🔒 A Python library package which provides **immutable data structures** - collections which cannot be modified after creation.

* [python-ictr](https://github.com/emcd/python-ictr/) ([ictr](https://pypi.org/project/ictr/) on PyPI)

  🪶 **Non-Intrusive Debugging** - A Python library which provides flavored traces, configuration hierarchies, customized outputs, and ready-made recipes for logging and debug printing.

## License 📄

This project is licensed under the terms of the Apache-2.0 license (see
[template/LICENSE.txt](https://github.com/emcd/rust-project-common/blob/master/template/LICENSE.txt)).

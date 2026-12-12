## MODIFIED Requirements

### Requirement: cargo-deny is not implied

The template MUST NOT render cargo-deny configuration unless the consumer enables it. The template MUST NOT render cargo-audit configuration. When enabled, the deny hook runs at the `pre-commit`, `pre-merge-commit`, and `pre-push` stages under the paired-suite rule.

#### Scenario: Default project

- **WHEN** a consumer generates a project from this template
- **THEN** the rendered tree contains no `deny.toml` and no cargo-audit hook

#### Scenario: Deny enabled

- **WHEN** a consumer enables the deny policy
- **THEN** the deny hook and its policy file render, and the hook runs at the paired merge and push stages

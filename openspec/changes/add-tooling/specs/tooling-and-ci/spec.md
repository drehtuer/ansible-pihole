# Spec Delta

## ADDED Requirements

### Requirement: Toolchain locked in the repository
ansible-core and every linter SHALL be declared in `pyproject.toml`, locked in `uv.lock` and installed with `uv sync --frozen`.

#### Scenario: Fresh checkout
- **WHEN** an operator runs `uv sync --frozen` in a fresh clone
- **THEN** `ansible-playbook`, the linters and `invoke` are available from `.venv` at the locked versions

### Requirement: One lint command, locally and in CI
`uv run invoke lint` SHALL run yamllint (strict), ansible-lint (production profile), a syntax check of every playbook, ruff, shellcheck, actionlint, zizmor and the prek hygiene hooks. The lint workflow SHALL run the same command on every pull request and every push to `main`.

#### Scenario: Pull request
- **WHEN** a pull request is opened
- **THEN** the lint workflow runs `invoke lint`, and a finding fails it

### Requirement: Pinned actions
Every action in a workflow SHALL be pinned to a full commit SHA, with its release as a comment, and every checkout SHALL set `persist-credentials: false`.

#### Scenario: New action
- **WHEN** a workflow uses an action by tag only
- **THEN** zizmor fails the lint run

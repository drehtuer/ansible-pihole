# Proposal

## Why

The Pi-hole's configuration is to live in this repository. Like
ansible-drehtuer and ansible-homeassistant, the repository needs the
following, before any role lands:

- a locked toolchain;
- one command for each check;
- a CI gate.

## What Changes

- `pyproject.toml` + `uv.lock`: ansible-core 2.22 and the linters.
- `tasks.py`: `invoke` tasks for ping, run-playbook (with `--check` and
  `--diff`), clean, and `lint` with one subtask per linter:
  - yamllint, ansible-lint and a playbook syntax check;
  - ruff and shellcheck;
  - actionlint and zizmor;
  - the prek hygiene hooks;
  - OpenSpec.
- `.github/workflows/lint.yml`: runs `invoke lint`, with actions pinned by
  SHA. Renovate keeps the pins current.
- `.devcontainer/devcontainer.json`: the `ansible` image of
  drehtuer/BuildContainers; the lint workflow runs in the same image.
- `ansible.cfg`: points at a gitignored Vault password file.

## Out of scope

- The shared workflows of ansible-github (secret scanning, dependency
  review, Claude review). Adding this repository there is separate work.

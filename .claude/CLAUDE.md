# CLAUDE.md

Guidance for Claude Code in this repository. The project documentation is
`README.adoc`; plans and requirements are OpenSpec, under `openspec/`.

## Hard rules

- Never read, print, copy or transmit `vault/secret.txt`, the Ansible
  Vault password. It is gitignored (`/vault/`); keep it that way.
- Private data (password hashes, MAC addresses, tokens) goes into tracked
  files only as inline `!vault |` blocks (`ansible-vault encrypt_string`),
  never in plain text.
- The Pi-hole is the LAN's only ad-blocking resolver. Run a playbook with
  `uv run invoke run-playbook --check` first and read the diff before a
  real run.

## Conventions

- `uv run invoke lint` must pass before a change is finished; fix the code
  rather than loosening `.yamllint`, `.ansible-lint` or the ruff config.
- One branch and one pull request per task; never commit to `main`.
- A change under `openspec/changes/` is archived only once its outcome is
  verified on the Pi-hole.
- `uv run invoke clean` removes `log/ansible.log` once a run's log is no
  longer needed.

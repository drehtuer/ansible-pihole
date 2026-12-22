# Tasks

## 1. Toolchain and CI

- [x] 1.1 Add `pyproject.toml`, `.python-version` and `uv.lock`; verify `uv sync --frozen` installs the linters
- [x] 1.2 Add `.yamllint`, `.ansible-lint`, the ruff config, `.pre-commit-config.yaml` and `.github/actionlint.yaml`; verify `uv run invoke lint` passes
- [x] 1.3 Add `tasks.py` and `ansible.cfg`; verify `uv run invoke --list` shows the tasks
- [x] 1.4 Add `.github/workflows/lint.yml` and `.github/renovate.json5`; verify actionlint and zizmor pass
- [ ] 1.5 Verify the lint workflow passes on the pull request

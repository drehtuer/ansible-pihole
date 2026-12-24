"""
Task runner for ansible-pihole.

Every check CI performs is a task here, so CI and a local machine run the
same commands. Run with ``uv run invoke <task>``; the inventory, ``become``
and the Vault password file come from ``ansible.cfg``.
"""

from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

from invoke import Context, Exit, task

ROOT = Path(__file__).parent.resolve()
LOG_DIR = ROOT / "log"


def attached(*cmd: str) -> None:
    """
    Run a command attached to this terminal and fail like it did.

    Not through ``c.run``: Invoke relays the terminal through a pty of its
    own, and SSH host-key prompts behind that relay misbehave. Started
    directly, Ansible talks to the terminal itself.
    """
    result = subprocess.run(cmd, cwd=ROOT, check=False)
    if result.returncode != 0:
        raise Exit(code=result.returncode)


def shell_scripts(c: Context) -> list[str]:
    """
    Every tracked shell script, in ``git ls-files`` order.

    Tracked ``*.sh`` files, plus extension-less files whose shebang names
    sh or bash.
    """
    listed = c.run("git ls-files -z", hide=True, echo=False, pty=False)
    scripts = []
    for name in filter(None, listed.stdout.split("\0")):
        path = ROOT / name
        if name.endswith(".sh"):
            scripts.append(name)
        elif "." not in path.name and path.is_file():
            with path.open("rb") as handle:
                first = handle.readline()
            if first.startswith(b"#!") and (b"sh" in first.split(b"/")[-1]):
                scripts.append(name)
    return scripts


@task
def clean(c: Context) -> None:
    """Remove the Ansible log of the last run."""
    shutil.rmtree(LOG_DIR, ignore_errors=True)


@task(pre=[clean])
def ping(c: Context) -> None:
    """Check that Ansible reaches the Pi-hole and can run Python there."""
    LOG_DIR.mkdir(exist_ok=True)
    attached("ansible", "all", "-m", "ansible.builtin.ping")


@task(
    pre=[clean],
    name="run-playbook",
    help={
        "playbook": "Playbook to run, e.g. playbooks/pihole.yml.",
        "check": "Dry run: change nothing and show the diff.",
        "tags": "Only run tasks with these tags (comma-separated).",
    },
)
def run_playbook(
    c: Context,
    playbook: str = "playbooks/site.yml",
    check: bool = False,
    tags: str = "",
) -> None:
    """Run one playbook against the Pi-hole."""
    if not (ROOT / playbook).is_file():
        raise Exit(f"No such playbook: {playbook}", code=2)
    LOG_DIR.mkdir(exist_ok=True)
    cmd = ["ansible-playbook", playbook]
    if check:
        cmd += ["--check", "--diff"]
    if tags:
        cmd += ["--tags", tags]
    attached(*cmd)


@task(name="lint-yaml")
def lint_yaml(c: Context) -> None:
    """Lint YAML via yamllint."""
    c.run("yamllint --strict .", pty=True)


@task(name="lint-ansible")
def lint_ansible(c: Context) -> None:
    """Lint the Ansible content via ansible-lint and a syntax check."""
    # ansible.cfg logs to log/; `invoke clean` removes it again.
    LOG_DIR.mkdir(exist_ok=True)
    c.run("ansible-lint", pty=True)
    for playbook in sorted((ROOT / "playbooks").glob("*.yml")):
        c.run(
            f"ansible-playbook --syntax-check {playbook.relative_to(ROOT)}",
            pty=True,
        )


@task(name="lint-python")
def lint_python(c: Context) -> None:
    """Lint and format-check Python via ruff."""
    c.run("ruff check .", pty=True)
    c.run("ruff format --check .", pty=True)


@task(name="lint-shell")
def lint_shell(c: Context) -> None:
    """Lint shell scripts via shellcheck, with its defaults."""
    scripts = shell_scripts(c)
    if not scripts:
        print("lint-shell: no shell scripts tracked")
        return
    c.run("shellcheck " + " ".join(scripts), pty=True)


@task(name="lint-workflows")
def lint_workflows(c: Context) -> None:
    """Lint the GitHub workflows via actionlint and zizmor."""
    c.run("actionlint", pty=True)
    c.run("zizmor --offline .", pty=True)


@task(name="lint-hygiene")
def lint_hygiene(c: Context) -> None:
    """Run the prek hygiene hooks over every file, report-only."""
    c.run(
        "prek run --all-files",
        pty=True,
        env={"SKIP": "no-commit-to-branch"},
    )


@task(name="lint-specs")
def lint_specs(c: Context) -> None:
    """
    Validate the OpenSpec specs and changes, where openspec is installed.

    OpenSpec is a Node tool and not part of uv.lock. The build container
    has it, so CI and the devcontainer always run this; elsewhere it is
    skipped when missing.
    """
    if shutil.which("openspec") is None:
        print("lint-specs: skipped, openspec is not installed")
        return
    c.run("openspec validate --all --strict --no-interactive", pty=True)


@task(
    pre=[
        lint_yaml,
        lint_ansible,
        lint_python,
        lint_shell,
        lint_workflows,
        lint_hygiene,
        lint_specs,
    ]
)
def lint(c: Context) -> None:
    """Run every linter."""

#!/usr/bin/python3
"""Set Pi-hole v6 configuration keys through ``pihole-FTL --config``."""

from __future__ import annotations

DOCUMENTATION = r"""
---
module: pihole_config
short_description: Set Pi-hole v6 settings in pihole.toml
description:
  - Reads C(/etc/pihole/pihole.toml) and sets every key in O(settings)
    whose value differs, with C(pihole-FTL --config <key> <value>), so FTL
    validates the value and picks it up.
  - Supports check mode and diff mode.
  - With O(strict), fails when pihole.toml marks a key as changed from its
    default (C(### CHANGED)) that O(settings) does not name, so every
    non-default setting on the host is stated in the repository.
options:
  settings:
    description: Dotted config key (C(dns.upstreams)) to desired value.
    type: dict
    required: true
  secret_settings:
    description:
      - Like O(settings), for values that must not appear in output, such
        as C(webserver.api.pwhash). Masked in the diff and in logs.
    type: dict
    default: {}
  strict:
    description: Fail on non-default keys that O(settings) leaves out.
    type: bool
    default: true
  path:
    description: The pihole.toml to read.
    type: path
    default: /etc/pihole/pihole.toml
"""

EXAMPLES = r"""
- name: Forward to OpenDNS
  pihole_config:
    settings:
      dns.upstreams: [208.67.222.222, 208.67.220.220]
"""

RETURN = r"""
changed_keys:
  description: The keys that were (or in check mode would be) set.
  returned: always
  type: list
  elements: str
"""

import json
import re
import tomllib

from ansible.module_utils.basic import AnsibleModule

SECTION = re.compile(r"^\s*\[([A-Za-z0-9_.]+)\]\s*$")
KEY = re.compile(r"^\s*([A-Za-z0-9_]+)\s*=")
MISSING = object()


def lookup(config: dict, key: str) -> object:
    """Return the value at a dotted key, or MISSING."""
    node: object = config
    for part in key.split("."):
        if not isinstance(node, dict) or part not in node:
            return MISSING
        node = node[part]
    return node


def non_default_keys(text: str) -> set[str]:
    """
    Every key pihole.toml marks ``### CHANGED``.

    FTL writes the marker after the value, which for a multi-line array is
    on its closing bracket, so the key is the last one that was opened.
    """
    section = ""
    key = ""
    found = set()
    for line in text.splitlines():
        if match := SECTION.match(line):
            section = match.group(1)
            continue
        if match := KEY.match(line):
            key = match.group(1)
        if "### CHANGED" in line and key:
            found.add(f"{section}.{key}" if section else key)
    return found


def to_cli(value: object) -> str:
    """Render a value the way ``pihole-FTL --config key value`` parses it."""
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, list):
        return json.dumps(value)
    return str(value)


def render(key: str, value: object, secret: bool) -> str:
    """Render one line of the diff."""
    shown = "********" if secret else json.dumps(value)
    return f"{key} = {shown}\n"


def main() -> None:
    """Run the module."""
    module = AnsibleModule(
        argument_spec={
            "settings": {"type": "dict", "required": True},
            "secret_settings": {"type": "dict", "default": {}, "no_log": True},
            "strict": {"type": "bool", "default": True},
            "path": {"type": "path", "default": "/etc/pihole/pihole.toml"},
        },
        supports_check_mode=True,
    )
    secret = set(module.params["secret_settings"])
    settings = {**module.params["settings"], **module.params["secret_settings"]}
    path = module.params["path"]

    try:
        with open(path, "rb") as handle:
            raw = handle.read()
    except OSError as err:
        module.fail_json(msg=f"Cannot read {path}: {err}")
    current = tomllib.loads(raw.decode())

    if module.params["strict"]:
        unmanaged = sorted(non_default_keys(raw.decode()) - set(settings))
        if unmanaged:
            module.fail_json(
                msg="Non-default settings on the host that the repository does "
                "not state; add them to pihole_settings: " + ", ".join(unmanaged),
                unmanaged=unmanaged,
            )

    changed_keys = []
    before = ""
    after = ""
    for key in sorted(settings):
        want = settings[key]
        have = lookup(current, key)
        if have is MISSING:
            module.fail_json(msg=f"Unknown Pi-hole setting: {key}")
        if have == want:
            continue
        changed_keys.append(key)
        before += render(key, have, key in secret)
        after += render(key, want, key in secret)

    if changed_keys and not module.check_mode:
        ftl = module.get_bin_path("pihole-FTL", required=True)
        for key in changed_keys:
            rc, out, err = module.run_command([ftl, "--config", key, to_cli(settings[key])])
            if rc != 0:
                module.fail_json(
                    msg=f"pihole-FTL --config {key} failed",
                    rc=rc,
                    stdout=out,
                    stderr=err,
                )

    result = {"changed": bool(changed_keys), "changed_keys": changed_keys}
    if module._diff and changed_keys:
        result["diff"] = {
            "before_header": path,
            "after_header": path,
            "before": before,
            "after": after,
        }
    module.exit_json(**result)


if __name__ == "__main__":
    main()

#!/usr/bin/python3
"""Make Pi-hole v6's adlists, domains and clients match a list."""

from __future__ import annotations

DOCUMENTATION = r"""
---
module: pihole_lists
short_description: Manage Pi-hole v6 adlists, domains and clients
description:
  - Makes the C(adlist), C(domainlist) and C(client) tables of
    C(gravity.db) hold exactly the given entries. Entries the arguments do
    not name are deleted, so the repository is the whole list.
  - Only the C(Default) group is supported. New rows join it through
    gravity.db's own triggers; any other group on the host is an error.
  - Does not rebuild gravity. Run C(pihole -g) after a change.
  - Supports check mode and diff mode.
options:
  adlists:
    description: Lists to subscribe to.
    type: list
    elements: dict
    default: []
    suboptions:
      address: {type: str, required: true}
      kind: {type: str, choices: [block, allow], default: block}
      enabled: {type: bool, default: true}
      comment: {type: str, default: ''}
  domains:
    description: Allowed and denied domains.
    type: list
    elements: dict
    default: []
    suboptions:
      domain: {type: str, required: true}
      kind: {type: str, choices: [allow, deny], required: true}
      regex: {type: bool, default: false}
      enabled: {type: bool, default: true}
      comment: {type: str, default: ''}
  clients:
    description: Named clients, by IP, subnet or MAC address.
    type: list
    elements: dict
    default: []
    suboptions:
      ip: {type: str, required: true}
      comment: {type: str, default: ''}
  path:
    description: The gravity database.
    type: path
    default: /etc/pihole/gravity.db
"""

EXAMPLES = r"""
- name: Subscribe to one blocklist
  pihole_lists:
    adlists:
      - address: https://raw.githubusercontent.com/StevenBlack/hosts/master/hosts
"""

RETURN = r"""
adlists_changed:
  description: Whether the adlists changed, so gravity must be rebuilt.
  returned: always
  type: bool
"""

import sqlite3

from ansible.module_utils.basic import AnsibleModule

ADLIST_TYPE = {"block": 0, "allow": 1}
DOMAIN_TYPE = {
    ("allow", False): 0,
    ("deny", False): 1,
    ("allow", True): 2,
    ("deny", True): 3,
}


class Table:
    """One gravity table: a unique key, and the columns compared."""

    def __init__(self, name: str, key: tuple[str, ...], columns: tuple[str, ...]) -> None:
        """Describe the table."""
        self.name = name
        self.key = key
        self.columns = columns

    def read(self, db: sqlite3.Connection) -> dict[tuple, tuple]:
        """Key to compared columns, for every row."""
        cols = ", ".join(self.key + self.columns)
        rows = db.execute(f'SELECT {cols} FROM "{self.name}"').fetchall()
        width = len(self.key)
        return {
            tuple(row[:width]): tuple("" if value is None else value for value in row[width:])
            for row in rows
        }

    def plan(self, have: dict[tuple, tuple], want: dict[tuple, tuple]) -> tuple[list, list, list]:
        """Rows to insert, update and delete."""
        insert = [k for k in want if k not in have]
        update = [k for k in want if k in have and have[k] != want[k]]
        delete = [k for k in have if k not in want]
        return insert, update, delete

    def apply(
        self,
        db: sqlite3.Connection,
        want: dict[tuple, tuple],
        plan: tuple[list, list, list],
    ) -> None:
        """Write the plan."""
        insert, update, delete = plan
        where = " AND ".join(f"{k} = ?" for k in self.key)
        for k in delete:
            db.execute(f'DELETE FROM "{self.name}" WHERE {where}', k)
        sets = ", ".join(f"{c} = ?" for c in self.columns)
        for k in update:
            db.execute(f'UPDATE "{self.name}" SET {sets} WHERE {where}', want[k] + k)
        cols = ", ".join(self.key + self.columns)
        marks = ", ".join("?" for _ in self.key + self.columns)
        for k in insert:
            db.execute(f'INSERT INTO "{self.name}" ({cols}) VALUES ({marks})', k + want[k])


def describe(table: Table, rows: dict[tuple, tuple]) -> str:
    """Render a table stably and readably for the diff."""
    lines = []
    for k in sorted(rows, key=str):
        fields = dict(zip(table.key + table.columns, k + rows[k], strict=True))
        lines.append(f"{table.name}: {fields}\n")
    return "".join(lines)


def main() -> None:
    """Run the module."""
    adlist_spec = {
        "address": {"type": "str", "required": True},
        "kind": {"type": "str", "choices": ["block", "allow"], "default": "block"},
        "enabled": {"type": "bool", "default": True},
        "comment": {"type": "str", "default": ""},
    }
    domain_spec = {
        "domain": {"type": "str", "required": True},
        "kind": {"type": "str", "choices": ["allow", "deny"], "required": True},
        "regex": {"type": "bool", "default": False},
        "enabled": {"type": "bool", "default": True},
        "comment": {"type": "str", "default": ""},
    }
    client_spec = {
        "ip": {"type": "str", "required": True},
        "comment": {"type": "str", "default": ""},
    }
    module = AnsibleModule(
        argument_spec={
            "adlists": {
                "type": "list",
                "elements": "dict",
                "default": [],
                "options": adlist_spec,
            },
            "domains": {
                "type": "list",
                "elements": "dict",
                "default": [],
                "options": domain_spec,
            },
            "clients": {
                "type": "list",
                "elements": "dict",
                "default": [],
                "options": client_spec,
            },
            "path": {"type": "path", "default": "/etc/pihole/gravity.db"},
        },
        supports_check_mode=True,
    )
    p = module.params

    tables = {
        "adlist": (
            Table("adlist", ("address", "type"), ("enabled", "comment")),
            {
                (a["address"], ADLIST_TYPE[a["kind"]]): (
                    int(a["enabled"]),
                    a["comment"],
                )
                for a in p["adlists"]
            },
        ),
        "domainlist": (
            Table("domainlist", ("domain", "type"), ("enabled", "comment")),
            {
                (d["domain"], DOMAIN_TYPE[(d["kind"], d["regex"])]): (
                    int(d["enabled"]),
                    d["comment"],
                )
                for d in p["domains"]
            },
        ),
        "client": (
            Table("client", ("ip",), ("comment",)),
            {(c["ip"],): (c["comment"],) for c in p["clients"]},
        ),
    }

    try:
        db = sqlite3.connect(p["path"])
    except sqlite3.Error as err:
        module.fail_json(msg=f"Cannot open {p['path']}: {err}")

    with db:
        groups = [row[0] for row in db.execute('SELECT id FROM "group"')]
        if groups != [0]:
            module.fail_json(
                msg=f"Only the Default group is supported; gravity.db has groups {groups}."
            )

        before = ""
        after = ""
        changed_tables = []
        for name, (table, want) in tables.items():
            have = table.read(db)
            plan = table.plan(have, want)
            if not any(plan):
                continue
            changed_tables.append(name)
            before += describe(table, have)
            after += describe(table, want)
            if not module.check_mode:
                table.apply(db, want, plan)
    db.close()

    result = {
        "changed": bool(changed_tables),
        "changed_tables": changed_tables,
        "adlists_changed": "adlist" in changed_tables,
    }
    if module._diff and changed_tables:
        result["diff"] = {
            "before_header": p["path"],
            "after_header": p["path"],
            "before": before,
            "after": after,
        }
    module.exit_json(**result)


if __name__ == "__main__":
    main()

# Tasks

## 1. Configuration

- [x] 1.1 Read the running Pi-hole's version, `pihole.toml` (keys marked `### CHANGED`), `gravity.db` adlists, domains, groups and clients, read-only
- [x] 1.2 Write the `pihole_config` module (check and diff mode, `strict` on unstated non-default keys, `secret_settings` masked); verify `invoke lint` passes
- [x] 1.3 Write the `pihole_lists` module (exclusive adlists, domains and clients, `Default` group only); verify `invoke lint` passes
- [x] 1.4 Capture the current state in `host_vars/pihole.yml`, with the password hash and the MAC addresses vaulted; verify the vaulted values decrypt
- [x] 1.5 Add the two `git.*` records; verify `invoke run-playbook --playbook playbooks/pihole.yml --check` reports only the `dns.hosts` change

## 2. Verification on the Pi-hole

- [ ] 2.1 Run `invoke run-playbook --playbook playbooks/pihole.yml`; verify a second run reports `changed=0`
- [ ] 2.2 Verify `dig git.drehtuer.net @192.168.89.44` and `dig git.drehtuer.de @192.168.89.44` return 10.7.0.1, and that the AAAA query returns no address
- [ ] 2.3 Verify a blocked domain still returns 0.0.0.0 and other lookups still resolve
- [ ] 2.4 Verify a LAN client that uses the FRITZ!Box as its resolver gets 10.7.0.1 (the FRITZ!Box rebind protection may need both names as exceptions)
- [ ] 2.5 Verify the lint workflow passes on the pull request

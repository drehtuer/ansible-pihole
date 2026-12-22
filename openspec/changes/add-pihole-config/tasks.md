# Tasks

## 1. Configuration

- [x] 1.1 Read the running Pi-hole's version, `pihole.toml` (keys marked `### CHANGED`), `gravity.db` adlists, domains, groups and clients, read-only
- [x] 1.2 Write the `pihole_config` module (check and diff mode, `strict` on unstated non-default keys, `secret_settings` masked); verify `invoke lint` passes
- [x] 1.3 Write the `pihole_lists` module (exclusive adlists, domains and clients, `Default` group only); verify `invoke lint` passes
- [x] 1.4 Capture the current state in `host_vars/pihole.yml`, with the password hash and the MAC addresses vaulted; verify the vaulted values decrypt
- [x] 1.5 Add the two `git.*` records; verify `invoke run-playbook --playbook playbooks/pihole.yml --check` reports only the `dns.hosts` change

## 2. Verification on the Pi-hole

- [x] 2.1 Run `invoke run-playbook --playbook playbooks/pihole.yml`; verify a second run reports `changed=0`
- [x] 2.2 Verify `dig` at 192.168.89.44 returns 10.7.0.1 (A) and `fd9c:a40e:a2a8::1` (AAAA) for both `git.*` names, answered from the local records rather than forwarded
- [x] 2.3 Verify `doubleclick.net` still returns 0.0.0.0, and that `example.com` and `fritz.box` still resolve
- [x] 2.4 Verify the same answers through the FRITZ!Box (192.168.89.1), so rebind protection does not drop them, and that `curl https://git.drehtuer.net/` from the LAN completes the TLS handshake via 10.7.0.1
- [ ] 2.5 Verify the lint workflow passes on the pull request

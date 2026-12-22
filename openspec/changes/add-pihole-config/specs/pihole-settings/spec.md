# Spec Delta

## ADDED Requirements

### Requirement: Settings come from the repository
Every `pihole.toml` key that differs from its FTL default SHALL be stated in `host_vars/pihole.yml`, either directly in `pihole_settings` or `pihole_secret_settings`, or derived from `pihole_interface`, `pihole_upstreams`, `pihole_local_dns_records` or `pihole_cname_records`. A run SHALL fail, before changing anything, when the host has a non-default key the repository does not state.

#### Scenario: Setting changed in the web interface
- **WHEN** an operator changes a setting in the web interface that the repository does not state, and then runs the playbook
- **THEN** the run fails and names the key, so it is either added to the repository or reverted

#### Scenario: Repeated run
- **WHEN** the playbook runs twice in a row
- **THEN** the second run reports no change

### Requirement: Upstream DNS
The Pi-hole SHALL forward queries to the resolvers in `pihole_upstreams`, in order: OpenDNS over IPv4 and IPv6.

#### Scenario: Upstreams on the host
- **WHEN** `pihole-FTL --config dns.upstreams` is run on the Pi-hole
- **THEN** it lists 208.67.222.222, 208.67.220.220, 2620:119:35::35 and 2620:119:53::53

### Requirement: Secrets are vaulted
The web interface password hash SHALL be stored only as an inline `!vault` string and SHALL be masked in the diff of a `--check --diff` run.

#### Scenario: Check run with a different password hash
- **WHEN** the hash on the host differs from the repository and a check run shows the diff
- **THEN** the diff shows the key with a masked value

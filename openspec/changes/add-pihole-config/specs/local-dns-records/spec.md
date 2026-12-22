# Spec Delta

## ADDED Requirements

### Requirement: Local DNS records
The Pi-hole SHALL answer the names in `pihole_local_dns_records` with their addresses, and the names in `pihole_cname_records` with their targets. These SHALL be the only Local DNS Records.

#### Scenario: Router name
- **WHEN** a LAN client queries `fritz.box` at 192.168.89.44
- **THEN** the answer is 192.168.89.1

### Requirement: Forgejo through the WireGuard tunnel
`git.drehtuer.net` and `git.drehtuer.de` SHALL resolve to the WireGuard server address 10.7.0.1 for the LAN, and SHALL NOT resolve to the public IPv6 address. The address SHALL match `wireguard.server.ip4` in ansible-drehtuer.

#### Scenario: IPv4 lookup
- **WHEN** a LAN client runs `dig git.drehtuer.net @192.168.89.44`
- **THEN** the answer is 10.7.0.1, and the same holds for `git.drehtuer.de`

#### Scenario: IPv6 lookup
- **WHEN** a LAN client queries the AAAA record of `git.drehtuer.net` at 192.168.89.44
- **THEN** the answer holds no address

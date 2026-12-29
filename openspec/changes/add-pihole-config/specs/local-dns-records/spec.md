# Spec Delta

## ADDED Requirements

### Requirement: Local DNS records
The Pi-hole SHALL answer the names in `pihole_local_dns_records` with their addresses, and the names in `pihole_cname_records` with their targets. Apart from `rethink.lan`, these SHALL be the only Local DNS Records.

#### Scenario: Router name
- **WHEN** a LAN client queries `fritz.box` at 192.168.89.44
- **THEN** the answer is 192.168.89.1

### Requirement: Record with its own TTL
The Pi-hole SHALL answer `rethink.lan` with 192.168.89.47 and a TTL of 60 seconds, from a `host-record` line in `misc.dnsmasq_lines`. This SHALL be the only raw dnsmasq line.

#### Scenario: rethink.lan lookup
- **WHEN** a LAN client runs `dig rethink.lan @192.168.89.44`
- **THEN** the answer is 192.168.89.47 with a TTL of 60

### Requirement: Forgejo, Artifact Keeper and Bambuddy through the WireGuard tunnel
`git.drehtuer.net`, `git.drehtuer.de`, `artifacts.drehtuer.net`, `artifacts.drehtuer.de`, `bambuddy.drehtuer.net` and `bambuddy.drehtuer.de` SHALL resolve, for the LAN, to carcosa's WireGuard server addresses 10.7.0.1 and `fd9c:a40e:a2a8::1`, and SHALL NOT resolve to carcosa's public addresses. The addresses SHALL match `wireguard.server.ip4` and `wireguard.server.ip6` in ansible-drehtuer.

#### Scenario: IPv4 lookup
- **WHEN** a LAN client runs `dig git.drehtuer.net @192.168.89.44`
- **THEN** the answer is 10.7.0.1, and the same holds for the other five names

#### Scenario: IPv6 lookup
- **WHEN** a LAN client queries the AAAA record of `git.drehtuer.net` at 192.168.89.44
- **THEN** the answer is `fd9c:a40e:a2a8::1`, not the public address of carcosa

#### Scenario: Through the FRITZ!Box
- **WHEN** a LAN client queries any of the names at the FRITZ!Box 192.168.89.1
- **THEN** it gets the same answers

#### Scenario: HTTPS from the LAN
- **WHEN** a LAN machine requests `https://git.drehtuer.net/`, `https://artifacts.drehtuer.net/` or `https://bambuddy.drehtuer.net/`
- **THEN** the TLS handshake succeeds

# Proposal

## Why

The Pi-hole at 192.168.89.44 is the home LAN's ad-blocking resolver, and
until now it was configured by hand through its web interface. Nothing
recorded how it was set up, so a failed SD card meant rebuilding it from
memory.

There is also a concrete gap. Forgejo on carcosa (`git.drehtuer.net`,
`git.drehtuer.de`) answers only on the WireGuard tunnel address 10.7.0.1.
The LAN reaches that tunnel through the FRITZ!Box, which routes
10.7.0.0/24 but carries no resolver. So LAN machines resolve the names to
the public address, where the TLS handshake is refused.

## What Changes

- The `pihole` role and `playbooks/pihole.yml` configure the running
  Pi-hole v6 from `host_vars/pihole.yml`:
  - upstream DNS servers;
  - Local DNS Records (A/AAAA and CNAME);
  - every other non-default `pihole.toml` setting;
  - the adlists, the allowed/denied domains and the named clients in
    `gravity.db`.
- Two custom modules do the work and support `--check --diff`:
  - `pihole_config` sets keys through `pihole-FTL --config` and fails
    when the host has a non-default setting the repository does not
    state.
  - `pihole_lists` makes the gravity tables hold exactly the listed
    entries.
- The starting values are read from the running Pi-hole, so the first run
  changes nothing but the new records.
- `git.drehtuer.net` and `git.drehtuer.de` resolve to the tunnel addresses
  10.7.0.1 and `fd9c:a40e:a2a8::1` for the LAN, and so do the `artifacts.*`
  names of Artifact Keeper, which listens there too. Without the AAAA record,
  the public AAAA would be forwarded, and clients prefer it.
- A run that changes `pihole.toml` flushes FTL's DNS cache, so a new
  record is not hidden behind a cached upstream answer.
- The web password hash and the clients' MAC addresses are stored as
  inline `!vault` strings.

## Out of scope

- The FRITZ!Box: its DHCP, its DNS forwarding to the Pi-hole and its
  DNS rebind protection are set by hand.
- Routing the tunnel's IPv6 network through the FRITZ!Box. That needs a
  new WireGuard configuration for the M_HvP peer, made in
  ansible-drehtuer. Until then, Linux clients try the AAAA first and
  fall back to IPv4.
- The operating system of the Pi (network, packages, updates) and Pi-hole
  version updates (`pihole -up`).
- Groups other than `Default`.
- Installing Pi-hole on an empty host: that is the `add-pihole-install`
  change.

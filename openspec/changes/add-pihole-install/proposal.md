# Proposal

## Why

The repository is meant to rebuild the Pi-hole from scratch, for example
on a new SD card. `add-pihole-config` configures a Pi-hole that is
already installed. The install step on an empty host is written, but it
has not been tried, because the only Pi-hole is in use.

## What Changes

- On a host without `/usr/local/bin/pihole`, the `pihole` role does the
  following:
  - seeds `/etc/pihole/pihole.toml` with the interface and the upstreams;
  - downloads the official installer;
  - runs it with `--unattended`.
- The configuration of `add-pihole-config` then applies as on the running
  host.
- The README documents how to rebuild the Pi-hole.

## Out of scope

- Writing the OS image (Raspberry Pi OS Lite, with the SSH user and key
  set in Raspberry Pi Imager) and the static address 192.168.89.44.
- Pinning a Pi-hole release: the installer takes the latest one.

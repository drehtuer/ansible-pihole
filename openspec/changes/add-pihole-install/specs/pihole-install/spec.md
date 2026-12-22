# Spec Delta

## ADDED Requirements

### Requirement: Install on an empty host
On a host without Pi-hole, the playbook SHALL install Pi-hole v6 with the official installer, unattended, using the interface and upstreams from the repository, and SHALL then configure it like an existing Pi-hole. On a host that has Pi-hole, the install steps SHALL be skipped.

#### Scenario: Rebuild on a new SD card
- **WHEN** the playbook runs against a fresh Raspberry Pi OS Lite with SSH access and passwordless sudo
- **THEN** Pi-hole is installed and configured, and a second run reports no change

#### Scenario: Existing Pi-hole
- **WHEN** the playbook runs against the existing Pi-hole
- **THEN** the installer is neither downloaded nor run

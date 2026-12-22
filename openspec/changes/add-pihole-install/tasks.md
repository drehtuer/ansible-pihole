# Tasks

## 1. Install

- [x] 1.1 Add the install block to the `pihole` role (seed `pihole.toml`, download the installer, run it unattended, guarded by `/usr/local/bin/pihole`); verify `invoke lint` passes and a check run on the installed Pi-hole skips it
- [ ] 1.2 Verify on a spare Raspberry Pi or SD card with Raspberry Pi OS Lite 12 (bookworm) that `invoke run-playbook` installs Pi-hole, the web interface accepts the existing password, and a second run reports `changed=0`
- [ ] 1.3 Document the rebuild steps in `README.adoc`, including restoring `vault/secret.txt` from the password manager

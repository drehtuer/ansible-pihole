# Spec Delta

## ADDED Requirements

### Requirement: Adlists, domains and clients come from the repository
The `adlist`, `domainlist` and `client` tables of `gravity.db` SHALL hold exactly the entries of `pihole_adlists`, `pihole_domains` and `pihole_clients`. Entries the repository does not list SHALL be removed. Only the `Default` group SHALL exist, and a run SHALL fail when the host has another.

#### Scenario: Adlist added in the web interface
- **WHEN** an operator adds an adlist in the web interface and then runs the playbook
- **THEN** the run removes it and rebuilds gravity, unless it was added to `pihole_adlists`

#### Scenario: Ad blocking
- **WHEN** a LAN client queries a domain from the subscribed lists, such as `doubleclick.net`, at 192.168.89.44
- **THEN** the answer is 0.0.0.0

### Requirement: Gravity is rebuilt after a list change
A run that changes adlists, domains or clients SHALL rebuild gravity (`pihole -g`), so the change takes effect without manual steps.

#### Scenario: New adlist
- **WHEN** an adlist is added to `pihole_adlists` and the playbook runs
- **THEN** the domains of that list are blocked once the run finishes

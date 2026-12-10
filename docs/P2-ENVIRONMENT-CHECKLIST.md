# P2 environment checklist

Hosting is intentionally undecided. This checklist is provider-neutral and targets a disposable test environment.

## Before provisioning
- [x] Hosting provider intentionally deferred until disposable test deployment passes.
- [ ] Choose local VM or isolated temporary VM for the disposable test environment.
- [ ] Confirm the selected host supports Debian 13+ or Ubuntu 24.04+.
- [ ] Confirm CPU, RAM, storage and backup capacity after workload sizing; no sizing assumption is made in this scaffold.
- [ ] Confirm data residency, access ownership and recovery expectations.
- [ ] Confirm whether MariaDB 11.8 is accepted for the first proof-of-install or whether PostgreSQL/PostGIS compatibility must be proven first.

## Runtime versions
- [ ] Python 3.14.x
- [ ] Node.js 24.x
- [ ] MariaDB 11.8 for the default test path
- [ ] Redis / Valkey 6+
- [ ] Yarn 1.22+
- [ ] pip 25.3+
- [ ] Git and Bench CLI compatible with Frappe v16

## Security and operations
- [ ] Use synthetic records only.
- [ ] Do not commit secrets or environment files.
- [ ] Restrict SSH / administrator access to approved operators.
- [ ] Configure TLS before exposing the test site publicly.
- [ ] Configure automated backups and test a restore.
- [ ] Keep private files outside public web paths.
- [ ] Record installed app versions and commit SHAs.
- [ ] Do not connect production investor data during P2.

## Exit criteria
- [ ] Frappe v16.65.0 and ERPNext v16.63.0 install together on a disposable site.
- [ ] EGID app installs and migrates without error.
- [ ] Desk modules load for System Manager.
- [ ] Authenticated health API succeeds.
- [ ] Authorization tests demonstrate default-deny behavior for non-admin users.
- [ ] Backup and restore are demonstrated before any production planning.

# EGID — Pre-hosting validation and external hosting gate

**Decision:** hosting provider remains undecided. EGID must pass a disposable test deployment before an external hosting contract or production environment is selected.

## Environment stages

| Stage | Location | Data | Purpose | Exit gate |
|---|---|---|---|---|
| Development | Local workstation / isolated developer VM | Synthetic only | Build, unit tests, migrations | App installs and CI passes |
| Acceptance test (UAT) | Temporary isolated VM or managed trial | Synthetic only | End-to-end, role and workflow tests | Signed test report and resolved critical/high findings |
| Production | External hosting provider selected later | Approved real data | Live EGID | Hosting/security/backup approvals and release sign-off |

No public production URL, DNS, production credentials, customer data or external services are required for the first two stages.

## Test deployment sequence

Use the exact pins in `P2-VERSION-BASELINE.md` and the commands in `P1-SETUP-RUNBOOK.md`.

1. Prepare an isolated Debian 13+ or Ubuntu 24.04+ machine. Local VM is preferred for the first proof; an isolated temporary cloud VM is an acceptable alternative.
2. Install the pinned runtime prerequisites and Bench CLI.
3. Install Frappe v16.65.0 and ERPNext v16.63.0.
4. Create a disposable site; install ERPNext, then the EGID app from the approved branch/commit.
5. Run migrations and verify installed versions and app commit SHA.
6. Run the health endpoint, DocType load checks, portal API checks and staff dashboard checks.
7. Execute the P3 authorization test plan with synthetic users representing Investor A/B, Broker, Case Officer, Reviewer and Manager.
8. Exercise asset review/publish, brokerage lifecycle, service request, appointment, journey and finance handoff workflows.
9. Verify that EGID does not create accounting documents automatically.
10. Take a backup, restore it into a second disposable site, and verify the restored site.
11. Record logs, test results, known defects and exact version pins. Destroy the disposable site after preserving non-sensitive test evidence.

## Acceptance criteria

- [ ] Exact Frappe and ERPNext pins install together.
- [ ] EGID installs and migrates without manual schema edits.
- [ ] All expected DocTypes, roles, workspaces and API methods load.
- [ ] Investor A/B cross-record access tests pass (deny by default).
- [ ] Broker and staff permissions pass both positive and negative tests.
- [ ] Public endpoints expose only intentionally public/published data.
- [ ] No sensitive fields, internal notes or private attachments leak through the portal adapter.
- [ ] All workflows have successful and rejected-path tests.
- [ ] No financial transaction is created by an EGID handoff.
- [ ] Backup and restore are successful.
- [ ] No unresolved critical/high security defect remains.
- [ ] UAT report is approved before external hosting procurement.

## External host selection — only after UAT

Score providers against:
- Frappe/ERPNext v16 support and ability to pin exact versions.
- Region and data-residency requirements for Egyptian investor data.
- Managed backups, point-in-time recovery and demonstrated restore.
- TLS, WAF, network isolation, secrets management and MFA.
- Monitoring, alerting, incident response and support SLA.
- Database/storage performance, horizontal growth and background workers.
- Exportability and exit plan (site backup, files, database and DNS).
- Total cost, renewal terms, support and upgrade responsibility.

Do not select a production plan based on advertised CPU/RAM alone. Benchmark the real EGID workload in UAT first.

## Explicit non-actions

This repository change does not provision a cloud account, VM, DNS record, TLS certificate, production database, or external hosting subscription. It does not deploy the application. Those steps remain gated on a selected provider and authorized access. Never commit credentials, private keys, database dumps or real investor records.

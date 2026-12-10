# P2 — Version and runtime baseline

**Checked:** 2026-12-10  
**Purpose:** disposable development / compatibility-test environment, not production approval.

## Release pins

| Component | Selected pin | Basis |
|---|---|---|
| Frappe Framework | v16.65.0 | Latest Frappe release observed on 2026-12-10 |
| ERPNext | v16.63.0 | Latest ERPNext release observed on 2026-12-10 |
| Major line | version-16 | Both products are on v16 |
| Python | 3.14.x (3.14 series) | Frappe v16 metadata requires >=3.14,<3.15 |
| Node.js | 24.x | Frappe v16 installation prerequisites |
| MariaDB | 11.8 | Frappe v16 installation prerequisites |
| Redis / Valkey | 6+ | Frappe v16 installation prerequisites |
| Yarn | 1.22+ | Frappe v16 installation prerequisites |
| pip | 25.3+ | Frappe v16 installation prerequisites |
| OS | Debian 13+ or Ubuntu 24.04+ | Current official installation guide |

ERPNext v16 declares a Frappe dependency range of >=16.60.0,<17.0.0; Frappe v16.65.0 satisfies that declared range. This is metadata compatibility, not a substitute for installing and testing the pair together.

## Why v16
The official support table lists v15 support planned through end-2027 and v16 through end-2029. For a new system, v16 provides the longer stated support horizon. Re-evaluate this pin before production and apply tested security/patch releases.

## Database decision
Use MariaDB 11.8 for the first disposable Bench install to stay on the documented standard v16 path. Frappe's installation guide also describes PostgreSQL as an option; do not assume that the complete EGID + ERPNext + PostGIS combination is validated. If preserving PostgreSQL/PostGIS as the operational database is a hard requirement, create a separate proof-of-compatibility before adopting it.

## Pinning policy
- Keep Frappe and ERPNext on major line 16.
- Pin exact tags in test and production deployment records.
- Update the pins only through a reviewed change to this file and a successful install/migrate + regression test.
- Never deploy directly from develop.
- Do not run database migrations on production until a tested backup and restore exists.

## Source references
- Frappe release: https://github.com/frappe/frappe/releases/tag/v16.65.0
- ERPNext release: https://github.com/frappe/erpnext/releases/tag/v16.63.0
- Frappe version support: https://frappe.io/support-versions
- Frappe installation prerequisites: https://docs.frappe.io/framework/user/en/installation
- ERPNext dependency metadata: https://github.com/frappe/erpnext/blob/v16.63.0/pyproject.toml

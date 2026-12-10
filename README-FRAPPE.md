# EGID Frappe / ERPNext P2 baseline

This branch contains the initial EGID Frappe app scaffold and a pinned compatibility baseline for a disposable development/test environment.

## Selected model
- Frappe: identity, server-side authorization, DocTypes, workflows, APIs, audit and background jobs.
- Custom app egid: investor profiles, industrial listings, brokerage, investor journey and professional service requests.
- ERPNext: accounting, invoices/collections, procurement, suppliers, stock and enterprise fixed assets.
- Investor portal remains the external UI; Frappe Desk serves staff and administrators.

## P2 version baseline
See docs/P2-VERSION-BASELINE.md and docs/P2-ENVIRONMENT-CHECKLIST.md. The selected initial target is Frappe v16.65.0 + ERPNext v16.63.0. Do not silently float production to a newer tag; validate and update the lock record deliberately.

## Database and legacy prototype
MariaDB 11.8 is the default for the first Frappe/ERPNext proof-of-install because it is the documented v16 baseline. Frappe documentation also discusses PostgreSQL as an option; using PostgreSQL for EGID requires an explicit compatibility proof for the exact ERPNext release, custom apps and PostGIS requirements. The earlier EGID3 PostgreSQL/PostGIS prototype is not deleted, migrated or replaced by this decision.

## Install into a disposable compatible Bench
Follow the pinned sequence in docs/P1-SETUP-RUNBOOK.md. The current repository branch is the EGID app source; Frappe and ERPNext must be pinned to the matching release tags before migration.

## Limitations
Scaffold only: no Bench, Site, database, host or production deployment has been provisioned. Only System Manager permissions are declared; business roles and investor-level isolation are not granted until implemented and tested. API listing uses permission-aware frappe.get_list. No ERPNext financial documents are created automatically. CI checks Python compilation and JSON syntax only; it does not install Frappe or run integration tests. No credentials or customer data are included.

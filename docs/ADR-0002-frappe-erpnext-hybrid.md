# ADR-0002 — Frappe + ERPNext hybrid
**Status:** Selected implementation direction; production remains gated.

## Context
The earlier EGID3 baseline describes PostgreSQL/PostGIS. The project owner approved Frappe Framework + ERPNext while retaining the EGID investor portal as the external UI.

## Decision
- Frappe provides identity, server-side authorization, DocTypes, workflows, APIs, audit and background jobs.
- Custom app egid owns investor profiles, industrial listings, brokerage, investor journey and professional service requests.
- ERPNext owns accounting, invoices/collections, procurement, suppliers, stock and organizational fixed assets.
- Investor portal remains the external UI; Frappe Desk serves staff and administrators.
- Frappe and ERPNext initially run on compatible releases in one Bench/Site, subject to validation.
- The initial P2 test baseline is Frappe v16.65.0 + ERPNext v16.63.0.
- MariaDB 11.8 is the default database for the first proof-of-install. PostgreSQL is not ruled out, but the combined ERPNext + EGID + PostGIS path requires an explicit compatibility test.
- Existing PostgreSQL/PostGIS prototypes are not deleted or migrated by this decision.

## Boundaries
An EGID industrial listing is not an ERPNext fixed asset. Portal traffic uses authenticated APIs only. Requests do not create financial documents until commercial conditions and approval are met.

## Supersession and migration
This selects Frappe/ERPNext for the new transactional application layer. It does not authorize dropping the SQL prototype or removing GIS capabilities. Reconcile legacy schema and GIS requirements before production.

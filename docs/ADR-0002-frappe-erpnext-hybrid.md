# ADR-0002 — Frappe + ERPNext hybrid
**Status:** Selected for P1; production remains gated.

## Context
The earlier EGID3 baseline describes PostgreSQL/PostGIS. The project owner subsequently approved Frappe Framework + ERPNext while retaining the EGID investor portal as the external UI.

## Decision
- Frappe provides identity, server-side authorization, DocTypes, workflows, APIs, audit and background jobs.
- Custom app `egid` owns investor profiles, industrial listings, brokerage, investor journey and professional service requests.
- ERPNext owns accounting, invoices/collections, procurement, suppliers, stock and organizational fixed assets.
- Investor portal remains the external UI; Frappe Desk serves staff and administrators.
- Frappe and ERPNext initially run on compatible releases in one Bench/Site, subject to validation.
- The new transactional site uses the database supported by the selected Frappe release. Existing PostgreSQL/PostGIS prototypes are not deleted or migrated.

## Boundaries
An EGID industrial listing is not an ERPNext fixed asset. Portal traffic uses authenticated APIs only. Requests do not create financial documents until commercial conditions and approval are met.

## Supersession
This supersedes PostgreSQL/PostGIS only for the new transactional application layer. It does not authorize dropping the SQL prototype or removing GIS capabilities. Reconcile legacy schema and GIS requirements before production.

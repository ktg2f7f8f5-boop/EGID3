# EGID Frappe / ERPNext P1
This branch adds an installable Frappe app scaffold to the EGID workspace.

## Selected model
- Frappe: identity, server-side authorization, DocTypes, workflows, APIs, audit and background jobs.
- Custom app `egid`: investor profiles, industrial listings, brokerage, investor journey and professional service requests.
- ERPNext: accounting, invoices/collections, procurement, suppliers, stock and enterprise fixed assets.
- Investor portal remains the external UI; Frappe Desk serves staff and administrators.

## Architecture reconciliation
The earlier EGID3 baseline describes PostgreSQL/PostGIS. Frappe/ERPNext require a MariaDB-based application stack. ADR-0002 records the selected hybrid direction for the new transactional layer, but does not authorize deleting or migrating the existing SQL prototype. Reconcile GIS and legacy schema requirements before production.

## Install into a compatible Bench
Pin compatible Frappe and ERPNext releases first:
```bash
bench get-app https://github.com/ktg2f7f8f5-boop/EGID3.git --branch codex/egid-frappe-erpnext-p1
bench --site <site-name> install-app egid
bench --site <site-name> migrate
```

## Limitations
Scaffold only: no Bench, Site, database or production deployment has been provisioned. Only System Manager permissions are declared; business roles and investor-level isolation are not granted until implemented and tested. API listing uses permission-aware `frappe.get_list`. No ERPNext financial documents are created automatically. CI checks Python compilation and JSON syntax only; it does not install Frappe or run integration tests. No credentials or customer data are included.

## Next gates
1. Pin Frappe/ERPNext versions.
2. Reconcile the PostgreSQL/PostGIS prototype with hybrid data ownership.
3. Implement investor-to-user identity mapping and record-level authorization.
4. Add approved roles, workflows, audit events and private attachment policy.
5. Install/migrate on a disposable Bench with synthetic data before production.

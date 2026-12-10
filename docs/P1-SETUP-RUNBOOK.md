# P2 setup runbook — pinned test baseline

Hosting remains undecided; the environment is new; runtime surfaces are the investor portal plus Frappe Desk. Use a disposable non-production environment only.

## Pinned release sequence
1. Provision Debian 13+ or Ubuntu 24.04+.
2. Install the prerequisites listed in docs/P2-VERSION-BASELINE.md.
3. Install a Bench CLI version compatible with Frappe v16.
4. Initialize Bench on the v16 line, then checkout the exact Frappe tag.
5. Fetch ERPNext on the v16 line, then checkout its exact tag.
6. Create a disposable site, install ERPNext, then install EGID.
7. Run migrations and smoke tests using synthetic data only.

~~~bash
# Create the Bench using the v16 branch, then pin the exact tested release.
bench init egid-bench --frappe-branch version-16 --python python3.14
cd egid-bench
git -C apps/frappe checkout v16.65.0

# Fetch ERPNext on the compatible major line, then pin the exact release.
bench get-app https://github.com/frappe/erpnext --branch version-16
git -C apps/erpnext checkout v16.63.0

# Create a non-production site and install the ERP application.
bench new-site <test-site>
bench --site <test-site> install-app erpnext

# Fetch the EGID source branch and install the custom app.
bench get-app https://github.com/ktg2f7f8f5-boop/EGID3.git --branch codex/egid-frappe-erpnext-p1
bench --site <test-site> install-app egid
bench --site <test-site> migrate
bench --site <test-site> list-apps
~~~

If the Bench CLI rejects a tag checkout or dependency resolution, stop and resolve the exact version compatibility rather than switching to develop or silently floating branches.

## Smoke checks
- Confirm Frappe and ERPNext versions match the P2 pins.
- Confirm EGID modules appear in Desk for System Manager.
- Call /api/method/egid.api.health.ping using an authenticated session.
- Verify unauthorized users cannot read EGID DocTypes.
- Verify published-asset listing is permission-scoped.
- Confirm no ERPNext financial document is created by an EGID intake action.

## Do not proceed to production
Production remains blocked until hosting, domain, TLS, data residency, backup/restore, role design, investor identity mapping, record-level authorization, and regression tests are approved.

# P2 setup runbook — pinned test baseline

Hosting remains undecided; the environment is new; runtime surfaces are the investor portal plus Frappe Desk. Use a disposable non-production environment only.

## Pinned release sequence
1. Provision Debian 13+ or Ubuntu 24.04+.
2. Install the prerequisites listed in `docs/P2-VERSION-BASELINE.md`.
3. Install a Bench CLI version compatible with Frappe v16.
4. Initialize Bench on the v16 line, then checkout the exact Frappe tag.
5. Fetch ERPNext on the v16 line, then checkout its exact tag.
6. Create a disposable site, install ERPNext, then install EGID from the repository's currently approved integration branch.
7. Run migrations and smoke tests using synthetic data only.

## Disposable installation commands

Run these commands on the isolated test host. The site name below is an example reserved for this disposable environment; replace it only if the host's site naming policy requires a different local name.

~~~bash
# Create the Bench using the v16 branch, then pin the exact tested release.
bench init egid-bench --frappe-branch version-16 --python python3.14
cd egid-bench
git -C apps/frappe checkout v16.65.0

# Fetch ERPNext on the compatible major line, then pin the exact release.
bench get-app https://github.com/frappe/erpnext --branch version-16
git -C apps/erpnext checkout v16.63.0

# Create a non-production site and install ERPNext.
bench new-site egid-test.local
bench --site egid-test.local install-app erpnext

# Fetch EGID from the approved repository branch and install the custom app.
bench get-app https://github.com/ktg2f7f8f5-boop/EGID3.git --branch codex/egid3-phase3-foundation
# Pin EGID to the reviewed source snapshot used for this P2 baseline.
git -C apps/egid checkout bc120521c6c39d7cc89424e6378bd05530589e6e
bench --site egid-test.local install-app egid
bench --site egid-test.local migrate
bench --site egid-test.local list-apps
~~~

The EGID package name is `egid` (confirmed by the repository's `pyproject.toml`, `setup.py`, and `egid/__init__.py`). The source branch is `codex/egid3-phase3-foundation`; for this P2 baseline, pin the app checkout to commit `bc120521c6c39d7cc89424e6378bd05530589e6e` after fetching it. Do not use the retired `codex/egid-frappe-erpnext-p1` reference.

If the Bench CLI rejects a tag checkout or dependency resolution, stop and resolve the exact version compatibility rather than switching to develop or silently floating branches. Do not treat this runbook as proof that the selected release pair has installed successfully; record actual command output and commit SHAs in the installation evidence report.

## Smoke checks
- Confirm Frappe and ERPNext versions match the P2 pins.
- Confirm EGID modules appear in Desk for System Manager.
- Call `/api/method/egid.api.health.ping` using an authenticated session.
- Verify unauthorized users cannot read EGID DocTypes.
- Verify published-asset listing is permission-scoped.
- Confirm no ERPNext financial document is created by an EGID intake action.

## Do not proceed to production
Production remains blocked until hosting, domain, TLS, data residency, backup/restore, role design, investor identity mapping, record-level authorization, and regression tests are approved.

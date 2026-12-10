# EGID v4 static UI integration

## Current repository state
The approved EGID v4 investor interface is committed as the root `index.html`. Its original Arabic RTL markup and styling are preserved. The page loads the integration files from repository-local paths:

- `./frontend/egid-api-adapter.js`
- `./frontend/egid-v4-frappe-bridge.js`

## Runtime behavior
The adapter starts in demo mode unless a Frappe URL is configured and the health endpoint responds successfully. The bridge exposes a connection status and a published-assets read action. A successful health check does not by itself enable investor portal, brokerage, professional-service, or owner-asset workflows; those feature flags remain disabled by default until their corresponding server-side workflows pass acceptance tests.

## Deployment constraints
GitHub Pages serves static files only. It does not run Frappe, ERPNext, Python, background workers, or a database. The Pages deployment is therefore a static UI preview. Live data requires a separately provisioned Frappe site and a configured API base URL. No production backend or database is provisioned by this repository change.

## Acceptance checks
1. Confirm the deployed root `index.html` is the approved v4 interface.
2. Confirm the two repository-local integration scripts load.
3. Confirm an empty API URL remains in demo mode and does not claim synchronization.
4. With an actual Frappe site, verify `egid.api.health.ping` and `egid.api.assets.list_published_assets` using a least-privilege test account.
5. Keep investor, brokerage, professional-service, and owner-asset feature flags disabled until each workflow is separately tested.
6. Complete browser-based RTL, navigation, responsive-layout, accessibility, and form smoke tests against the deployed preview.

# EGID v4 static UI integration

## Purpose
This repository contains the Frappe API adapter and the v4 browser bridge. The original approved v4 HTML is maintained as a separate source artifact until it is committed to the repository; the simplified demo page must not be described as the v4 UI.

## Required files
- `frontend/egid-api-adapter.js`
- `frontend/egid-v4-frappe-bridge.js`
- The approved single-file v4 HTML supplied by the project owner.

## Add the integration to the approved v4 HTML
Insert the following immediately before `</body>`:

```html
<script src="./frontend/egid-api-adapter.js"></script>
<script>
  window.EGID_V4_CONFIG = {
    apiBaseUrl: "",
    features: {
      backend: true,
      investorPortal: false,
      brokerage: false,
      services: false,
      ownerAssets: false
    }
  };
</script>
<script src="./frontend/egid-v4-frappe-bridge.js"></script>
```

Keep the approved v4 markup, CSS, and existing application scripts unchanged. The adapter starts in demo mode unless a Frappe URL is configured and the health endpoint responds successfully. Feature flags other than the health check remain disabled by default until their corresponding workflows have passed server-side acceptance tests.

## Deployment constraints
GitHub Pages serves static files only. It does not run Frappe, ERPNext, Python, background workers, or a database. The Pages preview therefore remains a UI preview; live data requires a separately provisioned Frappe site and a configured API base URL.

## Acceptance checks
1. Confirm the approved v4 HTML is the deployed `index.html`.
2. Confirm both adapter scripts load with HTTP 200.
3. Confirm an empty API URL remains in demo mode and does not claim synchronization.
4. With an actual Frappe site, verify `egid.api.health.ping` and `egid.api.assets.list_published_assets` using a least-privilege test account.
5. Keep investor, brokerage, professional-service, and owner-asset feature flags disabled until each workflow is separately tested.

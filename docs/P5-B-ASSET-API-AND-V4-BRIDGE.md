# P5-B — Industrial asset API and v4 bridge

## Delivery choices
Preserve the v4 visual design and demo catalog. Investor-facing functions remain in the portal; staff operations remain in Frappe Desk.

## API contract
- `egid.api.assets.list_published_assets`: Guest-readable Published catalog with a strict public field allowlist. Its module remains free of private owner-field references to preserve the public API boundary.
- `egid.api.owner_assets.list_my_assets`: authenticated EGID Investor only; resolves the profile from the current session and returns only that profile's assets.
- `egid.api.owner_assets.create_my_asset`: authenticated EGID Investor only; owner is resolved server-side, the asset type is validated against the DocType options, and every new asset starts in Draft. Browser-supplied owner and status are ignored.

The Industrial Asset DocType currently defines only asset_title, asset_type, owner_investor, governorate, industrial_zone, area_sqm, asking_price, currency and listing_status. The API does not accept unmodeled image, geospatial or document fields.

## v4 bridge installation
Keep the original HTML file unchanged. Add these script tags after the v4 main application script and before `</body>`:

```html
<script>
window.EGID_CONFIG = {
  apiBaseUrl: document.getElementById('cms-api-url')?.value || '',
  features: { backend: true, investorPortal: false, ownerAssets: false, brokerage: false, services: false }
};
</script>
<script src="./egid-api-adapter.js"></script>
<script src="./egid-v4-frappe-bridge.js"></script>
```

The bridge changes the cloud health-check action to call the Frappe method endpoint, displays connected/demo status, and adds a separately loaded published-assets panel. The rich local demo catalog is not overwritten or merged because its matching, authority, license, utility, coordinate and readiness fields do not exist in the current DocType.

Enable `ownerAssets: true` only after site-level authentication, role, CSRF and cross-investor access tests pass. Same-origin/session cookies and Frappe CSRF are used; cross-origin requires explicit trusted-origin and cookie configuration.

## Safety and limits
No finance documents are created. No investor identifier is accepted from the browser. New assets enter Draft and use the existing review/approval/publish workflow. This source increment does not claim live-site connectivity or production deployment.

## Remaining P5
Investor Journey currently stores one current_stage and target date, not per-stage history/evidence/checklists. There is no appointment DocType. P5-C must define those schemas and workflows before wiring the 13-stage and booking UI. Brokerage and service endpoints remain feature-gated pending Frappe integration tests.

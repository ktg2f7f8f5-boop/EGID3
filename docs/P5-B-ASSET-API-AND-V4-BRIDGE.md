# P5-B — Industrial asset API and v4 bridge

## Delivery choices
Preserve the existing v4 visual design and demo catalog. The investor portal remains separate from staff operations in Frappe Desk. This increment adds schema-backed asset endpoints and a small browser bridge that can be loaded by the supplied v4 page.

## Asset API
- `egid.api.assets.list_published_assets`: Guest-readable published catalog with a strict public-field allowlist.
- `egid.api.assets.list_my_assets`: authenticated EGID Investor only; derives the investor profile from the current session and returns only assets owned by that profile.
- `egid.api.assets.create_my_asset`: authenticated EGID Investor only; derives owner from the session, validates the DocType's declared options and numeric inputs, and always creates a Draft asset. Browser-supplied owner and status are ignored.

The Industrial Asset DocType currently defines only: asset_title, asset_type, owner_investor, governorate, industrial_zone, area_sqm, asking_price, currency and listing_status. The API does not accept unmodeled image, geospatial, zoning-document or attachment fields.

## v4 bridge installation
Keep the original HTML file unchanged. Add these script tags near the end of the v4 page, after its main application script and before `</body>`:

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

The bridge updates the existing cloud health-check action to call the Frappe method endpoint, shows a clear connected/demo status, and adds a separately loaded published-assets panel beneath the existing market catalog. The local demo catalog is not overwritten or silently merged because its richer fields (matching, authority, licenses, utilities, coordinates and readiness) are not represented in the current Industrial Asset DocType.

Set `ownerAssets: true` only after the site's investor-role, CSRF and cross-investor permission tests pass. The adapter sends same-origin/session cookies and the Frappe CSRF token when available. Cross-origin deployment requires explicit trusted-origin and cookie configuration; do not disable CSRF.

## Safety boundaries
- Public catalog returns Published assets only.
- Private owner endpoints never accept an investor identifier from the browser.
- New investor assets always start in Draft and must pass the existing review/approval/publish workflow.
- No generic `/api/payments` bridge is used to create ERPNext accounting records.
- No invoices, journal entries or payment entries are created by these endpoints.
- Staff workflows remain in Frappe Desk.
- This source increment does not claim a live Frappe connection or production deployment.

## Remaining P5 work
The Investor Journey DocType currently stores one current stage and a target completion date; it does not model stage history, per-stage evidence/checklists or 13 independent stage records. No appointment/booking DocType currently exists. P5-C must add approved domain schemas and workflows before wiring those v4 functions. The existing portal endpoints for brokerage and professional services remain feature-gated and require Frappe integration tests before activation.

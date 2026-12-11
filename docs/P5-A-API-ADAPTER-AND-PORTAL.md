# P5-A — API adapter and investor portal foundation

## Approved delivery choices
- Preserve the existing EGID v4 experience and visual identity.
- Keep the investor portal separate from staff operations; staff use Frappe Desk.
- Deliver P5 in increments, with backend features enabled independently.

## What this increment adds
- A Frappe portal API that derives investor identity exclusively from the authenticated session and the unique `Investor Profile.user` link.
- A self-service response limited to the session investor's profile, journey and request summaries.
- Investor-owned brokerage and professional-service request creation. The server sets investor identity and initial status; caller-supplied investor IDs and workflow statuses are ignored.
- Brokerage requests are accepted only for an Industrial Asset whose `listing_status` is `Published`.
- A standalone browser adapter at `frontend/egid-api-adapter.js`. It uses a configurable base URL, session cookies and Frappe CSRF token; backend features are opt-in and failures return a demo-mode result instead of pretending that data synchronized.
- No ERPNext accounting document is created by either request endpoint.

## Endpoints
All private endpoints require an authenticated Frappe session and the `EGID Investor` role:
- `egid.api.portal.get_my_portal`
- `egid.api.portal.create_brokerage_request` — payload: `industrial_asset`, `request_type`
- `egid.api.portal.create_professional_service_request` — payload: `service_category`, optional `description`

Existing public catalog endpoint remains:
- `egid.api.assets.list_published_assets` — Published assets only, public field allowlist.

The browser adapter expects standard Frappe REST method envelopes (`message`) and same-site/session-compatible deployment. Cross-origin deployments must explicitly configure trusted origins, cookies and CSRF; do not weaken CSRF to make the demo work.

## UI integration contract
Before loading `frontend/egid-api-adapter.js`, the deployment may define:
```html
<script>
window.EGID_CONFIG = {
  apiBaseUrl: "", // deployment-provided Frappe origin; intentionally blank by default
  features: {
    backend: false,
    investorPortal: false,
    brokerage: false,
    services: false
  }
};
</script>
<script src="./frontend/egid-api-adapter.js"></script>
```
Listen for `egid:connection-change` to render a connection indicator. Do not mark the UI as connected until a successful API response. When the backend is absent or fails, keep the existing v4 local/demo experience and label it as local / not synchronized. Do not move passwords, API keys or session tokens into localStorage.

## V4 professional-service request UI
- Added a responsive request panel to the existing `page-services` screen.
- The panel submits only `service_category` and `description`; investor identity and initial status remain server-derived.
- The panel lists the authenticated investor's own service requests through the portal API.
- Categories match the current `Professional Service Request` DocType options: Legal, Engineering, Financial, Licensing, Technical, Feasibility Study and Other. The 13 service cards in the V4 catalog are not 13 independent backend categories; mapping those catalog entries to these seven request categories remains a product/data decision.
- The panel is loaded by the V4 Frappe bridge. The `services` feature flag remains opt-in and must be enabled only after the Frappe site, roles, schema migration and session/CSRF configuration are validated.

## Explicit schema gaps / next increments
The current five DocTypes do not define a meeting/appointment record, file-submission model, notification model, or detailed 13-stage evidence/checklist history. The Investor Journey DocType currently stores one `current_stage`, one `journey_status`, assignee and target date. Therefore this increment does not invent appointment endpoints or stage-history fields. P5-B/P5-C must first approve and add those domain schemas before wiring those v4 features.

## Security and operational boundaries
- The portal API never accepts an investor identifier from the browser.
- The API returns only the caller's own investor profile and requests.
- Internal brokerage notes, assigned broker identity and staff-only workflow fields are not returned.
- The public asset API remains separately allowlisted.
- Frappe Desk remains the staff UI; do not expose Desk permissions to public users.
- EGID owns investor, industrial asset, brokerage, journey and professional service records. ERPNext owns approved finance, purchasing, stock and accounting records.
- A request submission alone is not authorization to create invoices, journal entries, payments or other ERPNext financial documents.
- No production deployment or live-site integration is claimed by this increment.

## Validation status
Source-level CI tests cover endpoint guards and adapter configuration/fallback contracts. Frappe integration tests, cross-origin cookie/CSRF tests, permission penetration tests and real-site migrations remain required before enabling any private feature flag in production.

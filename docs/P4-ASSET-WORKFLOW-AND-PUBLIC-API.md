# P4 — Industrial asset workflow and public catalog API

## Implemented in this increment
- Server-side transition service for the Industrial Asset lifecycle.
- New records are required to start in Draft.
- Status changes are rejected unless invoked through the transition service.
- Draft to Pending Review is available to the owning investor (resolved from the authenticated session) or authorized staff.
- Pending Review to Approved is restricted to EGID Reviewer and EGID Manager.
- Approved to Published is restricted to EGID Manager.
- Staff-only transitions to Draft, Archived, Reserved and Closed are guarded by the service and constrained by the declared transition graph.
- Optional transition comments are added to the document timeline.
- Public catalog endpoint is explicitly guest-enabled, filters to Published only, and returns an allowlisted set of public fields. It does not expose owner_investor or internal review fields.
- CI now runs pytest source-level guard tests in addition to compilation and JSON validation.

## API
- Public catalog: egid.api.assets.list_published_assets
- Authenticated transition: egid.api.workflow.transition_asset

The transition endpoint accepts the asset identifier and target status. The server resolves the session user and checks roles/ownership; caller-supplied investor identity is not accepted.

## Important limitations
- Tests in this increment are static/source-level checks, not Frappe integration or penetration tests.
- The app has not been installed on a Bench/Site. Frappe hook behavior, DocType migration, role provisioning, REST access and timeline behavior still require a disposable Frappe v16 + ERPNext v16 site.
- The public catalog must be reviewed for business approval before enabling guest traffic in production.
- Field-level permissions, attachment authorization, rate limiting, audit retention and real integration tests remain deployment gates.

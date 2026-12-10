# API contract — P1 draft
Authenticated code entry points; not a production API guarantee.

| Method | Purpose | P1 behavior |
|---|---|---|
| `egid.api.health.ping` | Health | Returns app identity/version |
| `egid.api.assets.list_published_assets` | Published listings | Uses permission-aware `frappe.get_list`; excludes internal data |

Deferred until identity mapping and authorization exist: brokerage creation, journey retrieval/transitions, and professional service request creation.

Rules: validate ownership server-side; never trust role/status/assigned user from client; use response allowlists and pagination; exclude internal notes; apply idempotency to create/submit; audit sensitive transitions.

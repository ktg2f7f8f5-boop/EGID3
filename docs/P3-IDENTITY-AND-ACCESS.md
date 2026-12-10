# P3 — Identity, roles and record-level access

## Identity binding
- Each portal User is linked to one Investor Profile through a unique User Link field.
- The server resolves the investor from the authenticated session. Client-supplied investor IDs and roles are never authoritative.
- Unmapped users receive no investor-record access. Ownership is not inferred from email.

## Role matrix
| Role | Profile | Industrial Asset | Brokerage | Journey | Service Request |
|---|---|---|---|---|---|
| EGID Investor | Own read | Own records | Own read; no internal edits | Own read | Own read |
| EGID Broker | No general access | Published read | Assigned read/update | Assigned only | No access |
| EGID Case Officer | Operational | Operational | Operational | Operational | Operational |
| EGID Reviewer | Operational | Operational | Operational | Operational | Operational |
| EGID Service Provider | No access | No access | No access | No access | Denied pending verified assignment schema |
| EGID Manager | Operational | Operational | Operational | Operational | Operational |
| System Manager | Frappe administrator | Frappe administrator | Frappe administrator | Frappe administrator | Frappe administrator |

Operational access remains subject to workflow approval, audit and field-level controls.

## Enforcement
- List/report restrictions use permission_query_conditions.
- Direct document access uses has_permission.
- Both derive identity from the session and the server-side Investor Profile.user mapping.
- Unknown roles and unmapped users fail closed. System Manager delegates to Frappe administrator permissions.
- Service-provider access to Professional Service Request remains denied, including records with `assigned_to`, until the assignment schema and provisioning workflow are explicitly verified.
- Public APIs must return explicit allowlisted fields; internal notes and private attachments are never public fields.

## Asset approval lifecycle
Proposed progression: Draft → Pending Review → Approved → Published. Only authorized EGID staff may approve or publish. Owners and brokers must not set approval states directly. A dedicated transition method and workflow validation are still required; this increment does not claim to implement them.

## Data ownership
- EGID owns Investor Profile, Industrial Asset, Brokerage Request, Investor Journey and Professional Service Request.
- ERPNext owns accounting, invoices/collections, procurement, suppliers, stock and organizational fixed assets.
- An EGID industrial listing is not an ERPNext fixed asset. Financial documents require commercial validation and approval.

## Deployment gates and limitations
1. Add the unique User Link field to Investor Profile through DocType migration.
2. Create EGID roles on the target site and assign them only through an approved administrator process.
3. Verify the Professional Service Request schema. The policy expects investor and assigned_to fields; service-provider access remains denied.
4. Add integration tests on a disposable site with two synthetic investors and representative staff roles.
5. Verify hook behavior on the exact pinned Frappe release, including get_list, direct get_doc, reports, exports and REST methods.
6. Review field-level permissions, private files, background jobs and workflow transitions.
7. Do not connect the investor portal or deploy to production until all gates pass.

This is an implementation baseline, not a claim that a live site has been provisioned or security-tested.

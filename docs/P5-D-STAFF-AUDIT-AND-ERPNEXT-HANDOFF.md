# P5-D — Staff oversight, audit trail and ERPNext handoff

## Staff oversight
`egid.api.staff_dashboard.get_overview` is available to EGID Case Officer, EGID Reviewer and EGID Manager. It returns aggregate queue counts only. `get_audit_events` is EGID Manager-only and paginated.

## Audit trail
EGID Audit Event stores a server-stamped event label, reference, actor, timestamp and short details. The event helper is used when a finance handoff is requested. Existing business DocTypes retain Frappe change tracking where enabled; this event stream is an additional business event record.

## ERPNext boundary
EGID Finance Handoff is a controlled review queue, not an accounting transaction. An EGID Manager can create a handoff only for a Brokerage Request in Won status or a Professional Service Request in Completed status. The record captures purpose, justification, investor, reviewer and optional ERPNext reference fields.

This API deliberately creates no Sales Invoice, Payment Entry, Journal Entry, Purchase Invoice, Stock Entry or other ERPNext document. A separately approved finance process must review the handoff and create any ERPNext transaction in ERPNext under its own permissions and validations.

Endpoints:
- `egid.api.finance_handoff.create_finance_handoff`
- `egid.api.finance_handoff.list_finance_handoffs`
- `egid.api.staff_dashboard.get_overview`
- `egid.api.staff_dashboard.get_audit_events`

## Validation boundary
CI source tests and DocType JSON validation do not replace site migration, permission penetration tests, or ERPNext integration tests. No live site, external calendar, notification provider or financial document integration is claimed.

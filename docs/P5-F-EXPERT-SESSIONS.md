# Expert and consultant session scheduling

## Scope

Expert Sessions extend Professional Services. A client requests a consultation against an existing Professional Service Request. EGID staff assign a user who has the `EGID Service Provider` role. The assigned expert can propose or confirm a time, reschedule, cancel, or complete the session.

## Delivered repository changes

- Added the `Expert Session` DocType linked to the investor, Professional Service Request, and assigned expert user.
- Added preferred and scheduled time ranges, session type, mode (online / in person / phone), location, meeting URL, notes, request timestamp, and lifecycle status.
- Added `request_expert_session` for authenticated investors; it verifies ownership of the underlying service request and does not accept an expert assignment from the client.
- Added `get_my_expert_sessions` for investor-owned sessions, assigned-provider sessions, and staff views.
- Added `manage_expert_session` for EGID staff and the assigned expert. Only staff may assign/reassign the expert; providers may manage only sessions assigned to their own user.
- Added overlap checking per expert for Confirmed/Rescheduled sessions.
- When staff assigns or reassigns an expert, the linked Professional Service Request's `assigned_to` is synchronized. The provider receives read-only access to that assigned request only; unassigned requests remain hidden.
- Registered record-level and query-level permissions so clients see their own sessions and providers see only sessions assigned to them.
- Added source-contract tests.

## Lifecycle

`Requested → Proposed → Confirmed → Rescheduled → Cancelled / Completed`

Cancellation is also allowed from Requested, Proposed, and Confirmed. Completed sessions are terminal.

## API contract

- `egid.api.expert_sessions.request_expert_session(payload)`
- `egid.api.expert_sessions.get_my_expert_sessions()`
- `egid.api.expert_sessions.manage_expert_session(session_name, payload)`

The investor request payload accepts: `service_request`, `session_type`, optional `preferred_start` / `preferred_end`, optional `session_mode`, and optional `investor_notes`.

Staff management accepts: `expert_user`, `session_status`, `scheduled_start` / `scheduled_end`, `session_mode`, `location`, and `meeting_url`. An assigned expert may update scheduling details and status but cannot reassign the session.

## Production acceptance gates

- Run migrations and integration tests on a real Frappe site; source-contract tests do not prove runtime permissions or UI behavior.
- Add transaction-level locking or a database-backed availability reservation to prevent concurrent booking races.
- Define the official EGID timezone and normalize client/expert display and storage.
- Add notification delivery (email/in-app) for requests, proposed times, confirmations, changes, cancellations, and reminders.
- Build client and expert calendar UI, availability windows, working hours, leave/holiday rules, and calendar export/sync.
- Validate online meeting hosts against an approved domain policy; the current validation accepts syntactically valid HTTP(S) URLs only.
- Add audit trail and acceptance tests for Desk, API, reports, exports, and client/provider isolation.

This is a backend foundation, not a production-ready booking system. No live Frappe deployment or end-to-end browser test has been performed.

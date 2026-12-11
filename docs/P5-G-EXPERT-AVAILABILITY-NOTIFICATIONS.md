# Expert availability and session notifications

## Availability rules

Experts and authorized EGID staff can maintain recurring weekly availability slots with weekday, start/end time, optional effective dates, and supported session mode. Providers can edit only their own slots; staff can manage slots for any EGID Service Provider. The client-facing session request remains linked to an existing Professional Service Request and does not permit client-side expert assignment.

## API contract

- `egid.api.expert_sessions.get_my_expert_availability(expert_user=None)`
- `egid.api.expert_sessions.save_expert_availability(payload)`
- `egid.api.expert_sessions.delete_expert_availability(name)`

The EGID v4 expert panel includes a seven-day session calendar plus a weekly availability form and list for authenticated experts and authorized staff. The frontend adapter exposes the same methods.

Availability time validation normalizes Frappe Time values with `frappe.utils.get_time` before comparing them, avoiding incorrect lexical comparisons of non-zero-padded time strings.\n\n## Notifications

Session request, assignment, proposed/confirmed/rescheduled/cancelled/completed changes notify the linked investor and assigned expert through Frappe Notification Log. Email is queued when the recipient has an email address. Notification delivery failures are logged and do not roll back the scheduling action.

## Remaining production gates

- Define EGID's official timezone and enforce it consistently for recurring availability and session timestamps.
- Add date-specific leave/holiday exceptions and a full week/month calendar with availability overlays; the current calendar displays scheduled sessions for the next seven days.
- Enforce that confirmed slots fall within the expert's enabled availability; this first delivery exposes and manages availability but does not reject bookings outside it yet.
- Add transaction-level locking for simultaneous bookings and end-to-end tests on a live Frappe site.
- Configure email templates, sender identity, and outbound mail infrastructure.

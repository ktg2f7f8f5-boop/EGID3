# P5-E — Investor appointments

## Implemented

- Added the `Investor Appointment` DocType with investor/journey links, appointment type, preferred and confirmed time ranges, lifecycle status, location, meeting URL, request timestamp, and investor notes.
- Added server-side validation that start/end values are supplied together and that end is later than start.
- Added investor APIs: `get_my_appointments` lists only the session investor's records; `request_appointment` binds the new record to the authenticated investor and verifies journey ownership.
- Added staff-only `update_appointment` for the lifecycle: Requested → Confirmed/Cancelled; Confirmed → Rescheduled/Cancelled/Completed; Rescheduled → Confirmed/Cancelled/Completed.
- The staff update endpoint checks the caller's EGID staff role and DocType write permission, restricts mutable fields, validates meeting URLs, and rejects time ranges that overlap another Confirmed/Rescheduled appointment.
- Added source-contract tests for the API boundary, allowed transitions, overlap predicate, and URL validation.

## Important scheduling limitation

The current DocType has no assigned officer, room, site, or other calendar-resource field. The overlap check therefore treats the appointment calendar as one shared schedule. It is not yet resource-aware. Also, the check is a pre-save database query; without a dedicated scheduling resource and transactional locking/constraint strategy, simultaneous requests can still race. Do not treat it as a production-grade concurrency guarantee.

## Acceptance gates still open

- Run the app on a real Frappe site and execute integration tests for role/record-level permissions, API calls, Desk, reports, and exports.
- Add resource assignment (officer/site/room) and resource-scoped availability rules before enabling parallel appointments.
- Implement transactional concurrency protection for booking conflicts.
- Define the business timezone and normalize/display all appointment times consistently.
- Add audit events for staff status changes and validate external meeting hosts against an approved policy.
- Wire the investor and staff UI to these APIs, then perform authenticated end-to-end browser testing.

The repository CI source-contract tests do not replace live Frappe integration tests. This feature is not production-ready until the acceptance gates above pass.

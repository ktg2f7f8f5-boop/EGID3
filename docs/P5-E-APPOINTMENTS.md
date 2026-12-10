# P5-E — Investor Appointments
## Implementation note

**Branch:** `codex/egid3-phase3-foundation`  
**Scope:** Complete the missing Frappe DocType required by the existing appointment API.

## Implemented in source
- Added `Investor Appointment` under `egid/investor_management/doctype/investor_appointment/`.
- Added fields consumed by `egid.api.appointments`: investor, journey, appointment type, preferred and confirmed time ranges, status, location, meeting URL, request timestamp and investor notes.
- Added server-side validation that each time range is either fully empty or has an end later than its start.
- Added DocType role permissions for investor read access and operational staff read/write access. Existing record-level hooks continue to restrict investors to their own records; creation remains through the session-bound API.
- Added source contract tests in `tests/test_p5e_appointments.py`.

## Deliberate limitations
- This does not provision a Frappe site, run migrations, or prove the DocType loads on a live database.
- Appointment confirmation/rescheduling/cancellation workflow, collision detection, timezone policy and staff transition API remain outstanding.
- No calendar, email, WhatsApp or external scheduling integration is enabled.
- Do not treat appointments as production-ready until the integration and authorization tests below pass.

## Next acceptance gates
1. Install the app on a disposable Frappe v16 site and run migrations.
2. Verify the DocType loads and the existing `get_my_appointments` and `request_appointment` methods work with synthetic Investor A/B accounts.
3. Verify cross-investor isolation through Desk, API, reports and exports.
4. Implement and test staff-only confirmation/rescheduling/cancellation with conflict detection and explicit timezone handling.
5. Record the test evidence before enabling the appointment feature in the V4 adapter.

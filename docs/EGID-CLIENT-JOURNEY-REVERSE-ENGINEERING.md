# EGID — Reverse-Engineered Client Journey and Build Requirements
## تحليل دورة العميل من آخر نقطة تشغيل إلى نقطة الدخول

- **Status:** Engineering discovery / requirements baseline — not a production acceptance sign-off.
- **Target runtime:** Frappe v16 + ERPNext v16.
- **UI constraint:** Preserve EGID V4; native HTML/CSS/Vanilla JS only. No React.
- **Source baseline:** `codex/egid3-phase3-foundation` plus the bridge/config correction under PR #6.
- **Method:** Trace the terminal business outcome backwards through APIs, DocTypes, permissions, adapter methods, and actual V4 screens. Distinguish implemented source from runtime-proven behavior.

## 1. Executive finding

EGID already contains meaningful backend building blocks for industrial assets, investor-owned requests, professional services, investor journeys, appointments, expert sessions, staff oversight, audit events, and finance handoffs. The main issue is not a total absence of backend code: it is the incomplete end-to-end contract between the V4 UI, the browser adapter, Frappe APIs, DocTypes, staff operations, and terminal outcomes.

The current V4 authentication functions create a browser-local user object and save state in localStorage. They do not authenticate a Frappe User, create/link an Investor Profile, or assign server-side roles. Consequently, the UI's chosen role is demonstration state, not identity or authorization.

The current adapter also omits several backend capabilities already present in the repository (appointments and journey APIs), while brokerage workflow and finance-handoff review are not exposed as complete lifecycle APIs. These are integration and domain-workflow gaps that must be closed before a real client journey can be called complete.

## 2. Reverse trace: terminal outcome → first entry

### R10 — Financial closeout / ERPNext handoff

**Current source**
- `egid.api.finance_handoff.create_finance_handoff` accepts only a Brokerage Request in `Won` or a Professional Service Request in `Completed`.
- `list_finance_handoffs` reads the handoff queue.
- `EGID Finance Handoff` stores source, investor, purpose, status, justification, requester, reviewer fields, and optional ERPNext reference fields.
- The current implementation deliberately creates no Sales Invoice, Payment Entry, Journal Entry, Purchase Invoice, Stock Entry, or other ERPNext transaction.

**Build requirements**
1. Define the handoff review state machine and permitted reviewer roles/actions (accept, reject, cancel, add review notes, record ERPNext reference).
2. Enforce source eligibility and prevent duplicate active/completed handoffs for the same source according to an approved idempotency policy.
3. Record immutable actor/time/source audit events for every transition.
4. Keep EGID handoff separate from accounting. Any ERPNext document must be created only through a separately authorized finance action with segregation of duties and explicit approval.
5. Add staff UI/list/detail, filters, aging, and outcome visibility to authorized users.

**Acceptance**
- Ineligible sources are rejected; duplicate submissions are deterministic; only authorized reviewers can decide; every action is auditable; no accounting side effect occurs from a handoff alone.

### R9 — Brokerage/service completion and business outcome

**Current source**
- Brokerage Request DocType defines: `Submitted → Under Review → Qualified → Assigned → Visit Scheduled → Negotiation → Won/Lost/Cancelled`.
- Professional Service Request defines: `Submitted → Under Review → In Progress → Awaiting Investor → Completed/Rejected/Cancelled` with server-side service transitions and provider assignment.
- Finance handoff eligibility depends on the terminal business status above.

**Build requirements**
1. Add a brokerage domain service with an explicit transition graph, role matrix, assignment/reassignment, visit linkage, negotiation milestones, close/lost reason, and audit trail.
2. Keep internal broker notes and assignment data private from the investor; return only client-safe status and next action.
3. Define evidence required to mark Won (commercial agreement/approval references) or Lost (reason and close date).
4. Define service completion criteria and investor acceptance/feedback where required; distinguish work complete from commercially/financially closed.
5. Link every status change to a timeline event and notify the right internal/client recipients through approved channels.

**Acceptance**
- No direct status edits bypass the transition service; client and staff see role-appropriate status; Won/Completed cannot be asserted without required evidence; terminal records cannot silently reopen.

### R8 — Expert session delivery

**Current source**
- Investor requests a session against an existing investor-owned Professional Service Request.
- EGID staff assign a user with `EGID Service Provider`; the assigned expert may manage only their own assigned session.
- Session lifecycle: `Requested → Proposed → Confirmed → Rescheduled → Cancelled/Completed`, with cancellation allowed from earlier states.
- Weekly expert availability CRUD exists. Session changes generate Frappe Notification Log entries and queued email where an address exists.
- Conflict checking exists for confirmed/rescheduled sessions.

**Build requirements**
1. Add transaction-safe reservation/locking for simultaneous bookings; current pre-save checks are not concurrency-safe.
2. Enforce enabled expert availability and effective date windows when confirming a slot.
3. Define official EGID timezone and store/compare normalized timestamps; make client, staff, and expert displays consistent.
4. Add leave/holiday exceptions, full week/month calendar, reminders, cancellation policy, and calendar export/sync as approved.
5. Validate meeting providers against an approved host allowlist; syntactic HTTP(S) validation alone is insufficient.
6. Add notification templates, delivery state/retry visibility, and audit of delivery outcomes.

**Acceptance**
- No double-booking under concurrent requests; no confirmation outside expert availability; timezone round-trips are stable; investor sees only own sessions and expert sees only assigned sessions.

### R7 — Investor appointments and site visits

**Current source**
- `Investor Appointment` DocType and `egid.api.appointments` support investor-owned requests, staff updates, appointment types, preferred/confirmed ranges, location, meeting URL, and lifecycle states.
- Current overlap checking uses one shared calendar, not staff/site/room resources, and does not guarantee concurrency safety.
- The browser adapter does not currently expose the appointment methods; the main bridge does not wire the appointment lifecycle into V4.

**Build requirements**
1. Add adapter methods for `get_my_appointments` and `request_appointment`; expose staff-only `update_appointment` only through a protected staff workflow.
2. Add assigned officer, site/plot, room/resource, visit purpose, visit outcome, and linked asset/project references where approved.
3. Implement resource-scoped availability and transaction-safe conflict protection.
4. Define timezone, cancellation/rescheduling policy, reminders, and audit events.
5. Add investor timeline/card and staff scheduling queue; do not expose meeting URLs or internal notes to unauthorized users.

**Acceptance**
- Investor can request and track own visit; staff can confirm/reschedule/cancel; conflicts are resource-aware and safe under concurrent requests.

### R6 — Professional service request and fulfillment

**Current source**
- Server-owned service catalog contains 13 stable V4 identifiers.
- Investor can create a service request using a catalog code or supported legacy category.
- Staff can transition request status and assign a user with `EGID Service Provider`.
- The investor portal includes own service requests, but no complete event/timeline/notification model is established for the whole service lifecycle.

**Build requirements**
1. Preserve the 13 stable catalog identifiers and titles; define service owner, prerequisites, required inputs, outputs, SLA, pricing mode, and completion evidence per service.
2. Extend the request record or related child records to capture structured scope, project linkage, priority, due date, budget/approved quote, responsibility owner, client approvals, and deliverables.
3. Define status transition rules, provider access, reassignment, rejection reasons, client-waiting states, and closure/acceptance.
4. Add an investor-safe request timeline, staff work queue, and notifications for submission, assignment, clarification, progress, and completion.
5. Keep attachments disabled until a protected file-submission model, permissions, retention, and review are approved.

**Acceptance**
- Each service request has a canonical catalog code, owner, scope, status history, accountable assignee, and auditable completion evidence.

### R5 — Industrial brokerage request / deal room

**Current source**
- Investor may create a brokerage request only against a Published Industrial Asset; investor identity and initial status are derived server-side.
- DocType includes request type, status, assigned broker, request timestamp, and internal notes.
- The status vocabulary exists in schema, but there is no complete brokerage transition/assignment API contract or V4 adapter flow comparable to professional services.
- Internal notes and assigned broker identity must remain staff-only.

**Build requirements**
1. Implement a brokerage application service with the full status graph, transition guards, assignment, ownership, comments, and audit.
2. Add investor-safe read endpoint for own requests and client-safe fields only.
3. Add staff queues for unassigned, review, qualified, visit, negotiation, won/lost; enforce assignment and role scope.
4. Link visits, expert reviews, offers, negotiation rounds, decision reasons, and closeout evidence to the request.
5. Keep communication and negotiation inside EGID-controlled channels; no uncontrolled direct deal/contact exchange.

**Acceptance**
- A client can submit against a Published asset and track a safe status; only authorized staff can qualify, assign, negotiate, and close; every transition is auditable.

### R4 — Investor journey / project lifecycle

**Current source**
- Journey stages: Registration, Profile Verification, Needs Assessment, Opportunity Matching, Site Selection, Technical Review, Financial Review, Legal Review, Licensing, Contracting, Implementation, Operation Readiness, Completed.
- Backend supports investor-owned journey read and staff-only one-stage-at-a-time advancement, with a child-table stage history.
- `get_my_portal` returns only a compact journey summary; the dedicated journey API is not currently wired into the browser adapter.
- Current journey history does not yet represent a full stage checklist, assigned responsibility per requirement, evidence/document links, approvals, cost, or due dates.

**Build requirements**
1. Define stage entry/exit criteria, permitted transitions, hold/resume/cancel/reopen rules, stage owner, SLA, and escalation.
2. For each stage, define checklist items with required/optional, responsibility (EGID/client team/external party/deferred), status, due date, cost, evidence, notes, and approval actor.
3. Link opportunities, brokerage requests, appointments, service requests, experts, finance handoffs, and projects to one canonical journey.
4. Add full journey API read model and timeline to the investor UI; staff controls remain role-gated.
5. Define project handover from Contracting to Implementation and Operation Readiness, with explicit acceptance milestones.

**Acceptance**
- One canonical journey links all work; no stage can be skipped; stage history and checklist evidence are complete and traceable; investor sees progress and next required action.

### R3 — Industrial asset lifecycle and opportunity matching

**Current source**
- Industrial Asset schema currently contains title, type, owner, governorate, industrial zone, area, asking price, currency, and listing status.
- Owner can create Draft and list own assets. Asset status lifecycle is guarded: Draft → Pending Review → Approved → Published, with staff-controlled Reserved/Closed/Archived paths.
- Public catalog returns Published assets only and an allowlisted field set.
- Detailed industrial property requirements are not represented by the current minimal schema: plot dimensions, four-side boundaries, coordinate geometry, map links, utility capacities, fire defense, license status, payment terms, document checklist, legal review, visit evidence, and measured/calibrated plan.

**Build requirements**
1. Expand the asset model through reviewed child DocTypes/structured sections, not a single unbounded JSON/text field.
2. Define plot geometry source/provenance, coordinate reference system, boundary sides/lengths, dimension validation, map provider links, and a manual “unverified” state when coordinates are absent.
3. Add structured industrial facts: built-up/land area, shed/concrete construction, utilities, fire protection, license, payment/ownership/legal status, and allowed evidence.
4. Add review checklist and publish gate; no self-publishing and no public exposure of owner identity/internal evidence.
5. Keep GIS/PostGIS compatibility as a separate tested technical workstream; basic asset workflow must not depend on GIS availability.

**Acceptance**
- Public catalog contains only approved/published records; measurements and coordinates have provenance and verification state; incomplete records are visibly incomplete, not silently treated as verified.

### R2 — Investor identity, registration, verification, and provisioning

**Current source**
- Investor Profile has user link, name/type, email/phone/country, verification status, and profile status.
- Private APIs derive the investor profile from the authenticated Frappe session and require the EGID Investor role.
- Investor Profile DocType permissions are currently primarily System Manager; the implementation roadmap explicitly calls for a controlled provisioning workflow.
- V4 `submitLogin`, `submitRegister`, and inline guest auth set `state.user` in browser memory/localStorage; the selected role is client-side demonstration data, not Frappe authentication.

**Build requirements**
1. Replace demo auth path in connected mode with Frappe session login/logout and supported password reset/verification flows.
2. Create a secure registration/provisioning process: verify email/phone, deduplicate identity, create/link User and Investor Profile, assign only EGID Investor role after policy checks, and route verification to EGID staff.
3. Never allow a public registration form to select staff, broker, expert, manager, accountant, or administrator roles.
4. Support account states: pending verification, active, rejected/suspended/closed; define recovery, duplicate merge, consent, and audit.
5. Preserve guest browsing while gating submissions and restoring the exact pending action after authentication.
6. Keep passwords, session tokens, and privileged credentials out of localStorage and client logs.

**Acceptance**
- Login is backed by Frappe; investor identity is session-derived; no role escalation via browser form/payload; duplicate and unverified accounts cannot bypass approval.

### R1 — Public discovery and first contact

**Current source**
- V4 has public-facing home, market/opportunity, services, licensing, project, deal, detail, and account screens.
- Public asset API is allowlisted and Published-only.
- Guest gating exists in the V4 UI, but its auth continuation is currently local simulation unless connected authentication is implemented.

**Build requirements**
1. Public visitor can browse approved EGID content and Published industrial opportunities without seeing private records.
2. Every opportunity/service has a clear “request” action, prerequisites, and transparent next step.
3. A guest can begin a request, is prompted to authenticate, then resumes the same action without losing selected asset/service/context.
4. Official contact routing is by department; no unreviewed AI or user-generated public listing/content.
5. Arabic/English RTL/LTR, responsive mobile/tablet/desktop, and accessible status/empty/error states remain consistent.

**Acceptance**
- Guest browsing is read-only; public data is approved and allowlisted; lead capture and request continuation are reliable and auditable.

## 3. Cross-cutting requirements (apply to every stage)

- **One source of truth:** one canonical record per investor, asset, brokerage request, service request, appointment, expert session, journey, and finance handoff.
- **Ownership:** server derives investor/owner from the authenticated Frappe session; never trust a submitted investor ID.
- **Authorization:** role + record ownership + lifecycle state + field-level rules enforced server-side; UI hiding is not security.
- **Audit:** record actor, timestamp, action, source, before/after status, and reference; never leak private notes/secrets into audit summaries.
- **Notifications:** approved in-app/email channels, delivery state, retries, quiet hours, and human ownership of official responses.
- **Documents:** protected upload/download, allowlisted file types/sizes, ownership, review state, retention, and access audit before enabling.
- **Time:** one official timezone, normalized storage, explicit display timezone, DST/offset-safe APIs.
- **Localization:** server-owned stable identifiers; translated labels in dictionaries; never use translated text as a database key.
- **API:** versioned contracts, strict payload allowlists, stable response envelopes, pagination, idempotency on create/transition actions, structured errors.
- **Observability:** correlation/request IDs, safe logs, error monitoring, audit review, and health/readiness distinction.
- **ERPNext boundary:** EGID business handoff does not itself create accounting, inventory, procurement, or payment documents.
- **Demo separation:** local/demo state must be visibly marked and must never appear as synchronized backend data.
- **No React:** retain native Frappe + HTML/CSS/Vanilla JS integration.

## 4. Critical integration gaps confirmed by source inspection

| Gap | Evidence in current source | Required action |
|---|---|---|
| Authentication is simulated | V4 `submitLogin` / `submitRegister` assign `state.user` and call `saveState` | Frappe auth + provisioning; prohibit role selection for privileged roles |
| Appointment API not wired | `appointments.py` exists; adapter has no appointment methods | Adapter + investor/staff UI + resource-aware scheduling |
| Journey API not wired | `journey.py` exists; adapter has no journey methods | Adapter + stage timeline/checklist UI |
| Brokerage lifecycle incomplete | Status options exist in DocType; no dedicated brokerage transition API in portal/workflow contract | Domain service + staff/client endpoints + audit |
| Finance handoff review incomplete | Create/list APIs exist; no reviewer transition API | Review state machine + idempotency + staff UI |
| Investor portal read model incomplete | `get_my_portal` does not aggregate appointments/expert sessions/full journey history | Add authorized, paginated timeline/read model |
| Asset schema is minimal | Industrial Asset fields omit geometry, plot dimensions, utilities, legal/license/payment evidence | Structured asset schema + verification/publish checklist |
| Notifications uneven | Expert sessions notify; other lifecycle domains lack a unified notification contract | Event-driven notification policy and delivery audit |
| Booking safety incomplete | Conflict checks are pre-save queries; availability is not enforced for all confirmed slots | Transactional reservations/locking and availability rules |
| Real runtime not proven | CI/source contracts are not a persistent Frappe site or browser UAT | Disposable/live-like site integration and authenticated end-to-end tests |

## 5. Recommended build order derived from the reverse trace

Do not build screens in isolation. Build vertical slices where one client action traverses UI → adapter → API → DocType → permission → audit/notification → UI refresh.

1. **Identity/provisioning and portal read model** — required before any private customer journey.
2. **Brokerage lifecycle and investor journey linkage** — core EGID business path.
3. **Appointments and site visits** — shared scheduling service, resources, timezone, concurrency.
4. **Professional services and expert sessions** — structured service scope, provider assignment, availability enforcement, notifications.
5. **Terminal closeout and finance handoff review** — controlled outcome, idempotency, ERPNext boundary.
6. **Industrial asset detail expansion** — dimensions, geometry, utilities, legal evidence and review gate; GIS stays independently testable.
7. **Full V4 integration/UAT** — every role, empty/error states, mobile behavior, bilingual flow, security and regression.

## 6. End-to-end acceptance scenario

Use synthetic data only:
1. Guest opens a Published industrial asset and starts a Buy/Lease request.
2. Guest registers; Frappe verifies identity, provisions EGID Investor, and resumes the pending request.
3. Investor submits brokerage request; EGID reviews and assigns a broker.
4. EGID requests a site visit; investor selects preferred times; staff confirms a resource-backed appointment.
5. EGID links technical/legal/financial services to the same journey; each service receives an accountable provider and status timeline.
6. Investor requests expert consultation; staff assigns an expert; only available slots can be confirmed; notifications are delivered and audited.
7. EGID records negotiation and a Won/Lost outcome with required evidence.
8. Eligible Won/Completed source is handed to finance review; reviewer accepts/rejects; ERPNext transaction is created only through a separate authorized workflow.
9. Journey advances through all required stages with checklist/evidence, then reaches Completed.
10. Investor can see the permitted history, next action, and final outcome; no other investor can access any record.

## 7. Verification status and limitations

This document is a reverse-engineered requirements baseline from repository source and design documentation. It does **not** claim that all described behavior is implemented or running. Static/source tests, successful package installation in a disposable CI environment, a persistent Frappe site, and browser UAT are separate evidence levels. The next implementation increment must add contract tests for every gap above, then run migrations, role/ownership tests, and end-to-end browser tests on a disposable Frappe v16 + ERPNext v16 site before enabling live feature flags.

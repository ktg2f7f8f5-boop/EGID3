# P3 security verification plan

Run against a disposable Frappe v16 + ERPNext v16 site after installing the app and creating synthetic test roles and records.

## Required fixtures
- Investor A and Investor B, each linked to a distinct enabled User.
- One asset per investor plus Pending Review and Published assets.
- Brokerage requests for both investors; assign one request to Broker A.
- Journeys for both investors; assign one journey to a Case Officer.
- Service requests with verified investor and assigned_to fields.

## Assertions
1. Investor A can read only own profile and records; Investor B cannot be fetched by name or list query.
2. Investors cannot change ownership, workflow state, assignment, review fields or internal notes.
3. Broker A can read published assets and only assigned brokerage requests; cannot enumerate profiles.
4. Broker A cannot access another broker requests or change investor identity/assignment.
5. Staff roles can access operational records only within their approved role scope.
6. Unmapped users and Guest receive no protected-record access.
7. Restrictions apply to list, report, export and API methods; direct document access is separately denied.
8. Private attachments cannot be fetched by changing file URL or document identifier.
9. Unknown roles, DocTypes and permission types fail closed.
10. Only authorized staff can approve/publish assets.

## Pass criteria
All positive and negative assertions pass on the exact pinned releases. Record test output in CI. Python compilation and JSON validation are not security tests.

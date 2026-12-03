# EGID — Implementation Baseline

**Status:** Approved working baseline for the initial engineering workspace. Items marked “to decide” must not be silently treated as approved.

## 1. Platform model
EGID is an integrated brokerage and management platform. EGID administration controls intake, verification, matching, assignments, visits, negotiation tracking, deal progression, and commission records. Do not implement an unrestricted public marketplace for industrial properties.

## 2. Initial scope
- Industrial real estate only.
- Industrial property owners and authorized representatives.
- Industrial property listings/offers managed by EGID.
- Clients, brokerage assignments, visits, negotiations, deals, commissions, and verification.
- Professional/industrial advisory and company project services are part of the broader platform roadmap; implement them as separate bounded modules.

## 3. Architectural style
Use a **Modular Monolith** with explicit module boundaries and five layers:

| Layer | Responsibility |
|---|---|
| UI / Portals | Public browsing, client portal, expert/partner portal, admin portal |
| Domain Engines | Industrial real estate, brokerage, services/projects, expert registry, finance |
| Shared Engines | Identity, authorization, localization, notifications, audit, documents/exports, search |
| AI Orchestration | Controlled assistance, extraction, classification, translation, speech-to-text |
| Data & Platform | PostgreSQL, PostGIS, authentication, protected storage, realtime/events |

Modules should communicate through defined application interfaces and domain events, not direct cross-module table manipulation.

## 4. Industrial real-estate lifecycle
1. Owner/representative intake
2. Identity and authority verification
3. Property record creation and data validation
4. Offer review and publication approval
5. Client inquiry and qualification
6. Brokerage assignment by EGID
7. Visit scheduling and visit outcome
8. Negotiation and offer history
9. Deal completion or closure
10. Commission calculation and settlement tracking

Every state transition must be attributable to an actor and timestamp and recorded in the audit trail.

## 5. Unified Project File
The broader EGID roadmap uses a unified project file linking relevant client/company records, investment opportunities, GIS assets, feasibility studies, licensing, engineering/construction, equipment/suppliers, and HR/workforce records. Implement this as a governed aggregate/reference model; do not create unrestricted access between modules.

## 6. Roles and access
At minimum, design authorization for:
- Anonymous visitor
- Registered client
- Property owner/representative
- Expert/service provider
- Operations staff
- Finance staff
- Administrator / platform owner

Use least privilege, server-side authorization, and deny-by-default policies. Admin-only functions must never be protected solely by hiding UI elements.

## 7. Localization and documents
- Arabic and English must be supported throughout the application.
- Directionality must follow the active language (RTL for Arabic, LTR for English).
- Provide a persistent language switch.
- Translation/dictionary assistance should be available where useful without replacing the original source text.
- Printable/exported documents across modules should support a bilingual Arabic-English layout. Preserve the source values and distinguish translated labels from user-entered content.

## 8. Data and demo mode
- Use synthetic records only during initial testing.
- Mark demo records explicitly and prevent demo data from entering production workflows.
- Define seed scripts that can be safely rerun.
- Do not use real customer names, phone numbers, addresses, identity documents, or financial records in fixtures.

## 9. File and media restrictions
- No general customer file-upload feature in the initial public experience.
- Customer-facing image/video upload and publication are disabled.
- Media publication is an administration-controlled capability.
- If a narrowly scoped evidence intake is later approved, it must have file-type/size controls, malware scanning, quarantine, authorization, audit logging, retention rules, and explicit review status before use.

## 10. Audio handling
The approved test behavior is speech-to-text while retaining the original recording in a dedicated protected channel. Before production use, specify encryption, access roles, retention/deletion schedule, consent notice, and audit events. Never expose original recordings through public URLs.

## 11. Security baseline
- Secrets only in deployment secret stores/environment configuration; never commit them.
- Enforce authorization on the server and database layer.
- Validate and normalize all inputs.
- Use parameterized database access.
- Apply rate limits to authentication and public intake endpoints.
- Maintain immutable audit events for sensitive operations.
- Use private storage by default; issue short-lived authorized access only when required.
- Separate development, test, staging, and production environments.
- Add dependency, static-analysis, and automated test checks to CI.

## 12. Explicitly unresolved
The following require a separate decision before production implementation: final hosting/domain, production identity provider configuration, database region/backups, legal/privacy notices, data retention periods, payment provider, exact commission rules for each service, and operational SLAs.

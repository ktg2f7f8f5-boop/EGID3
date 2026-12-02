# المرجعية المعمارية | Architecture Baseline

## Logical architecture

```text
Customer / Staff / Admin portals
            |
     Web application (RTL/LTR)
            |
      API / Application layer
            |
  Identity + RBAC/ABAC + Module policy
            |
  Domain services (real estate, cases, CRM,
  licensing, projects, finance, experts)
            |
 PostgreSQL (RLS) ---- Audit event store
            |
 Restricted media vault (exceptional flows only)
            |
 Integrations: maps, speech-to-text, email/SMS,
 approved messaging channels, market data
```

## Architectural decisions
- Modular monolith first, with explicit domain boundaries. Split services only when operational evidence justifies it.
- PostgreSQL is the transactional source of truth. Every tenant/customer-owned record carries an ownership or organization scope.
- Authorization is evaluated server-side on every request. UI visibility is not authorization.
- Module availability is resolved from persisted feature/module state and enforced in API middleware and database policies where applicable.
- All state-changing business actions emit audit events with actor, action, target, timestamp, request correlation ID, and before/after metadata where safe.
- Integrations are behind adapters; no provider is hardwired into domain logic.
- AI agents operate through narrow tools and scoped service identities. Outputs are drafts or recommendations until an authorized human approves them.

## Core domains
- Identity & organizations
- Customer relationship and inquiries
- Industrial property inventory and matching
- Site/location and property attributes
- Service requests and workflow orchestration
- Licensing/compliance cases
- Experts and external offices
- Documents and bilingual rendering
- Communications and customer support
- Market intelligence
- AI orchestration and human approvals
- Audit, security, and platform administration

## Deployment boundary
Git hosting is a code collaboration mechanism only. Production uses independently managed hosting, domain, secrets, backups, monitoring, and access policies. Deployment provider selection remains an implementation decision and must be documented before production.

## Bilingual UX and documents
- Store canonical content independently of presentation locale.
- Use locale-aware labels and glossary terms.
- Support RTL for Arabic and LTR for English at component and document level.
- Exports default to paired Arabic/English sections or columns, with clear language labels and stable field ordering.
- Preserve source text alongside translations; record translation status and reviewer when applicable.

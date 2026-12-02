# EGID0 — Engineering Starter Kit v0.2

**Project:** بوابة مصر للتنمية الصناعية / Egypt Gateway for Industrial Development  
**Status:** Engineering baseline and implementation scaffold — not production-ready.

## What this package is
This package converts the approved project decisions into an implementation-oriented baseline: architecture, domain requirements, security controls, database starting point, API contracts, acceptance criteria, and a phased Codex execution plan.

It does **not** claim that the platform, integrations, AI agents, speech processing, or security controls have been implemented or penetration-tested.

## Start here
1. `docs/PROJECT_CHARTER.md`
2. `docs/ARCHITECTURE.md`
3. `docs/DOMAIN_REQUIREMENTS.md`
4. `security/SECURITY_BASELINE.md`
5. `database/migrations/001_initial_schema.sql`
6. `qa/ACCEPTANCE_CRITERIA.md`
7. `docs/CODEX_EXECUTION_PLAN.md`

## Approved product decisions captured
- Managed, centrally governed industrial real-estate brokerage as the first operational product.
- Demo data for EGID0; all business sectors represented, with server-enforced module states.
- Arabic and English UI; persistent language switch; bilingual Arabic/English document export by default.
- Customer responses: text or voice. Voice is transcribed; original audio is retained only in a restricted secure channel under an explicit retention policy.
- Official platform replies are written, reviewed, approved, and stored as records before sending.
- No customer image/video/file uploads in the ordinary workflow. Any exceptional registration evidence flow is admin-only, quarantined, reviewed, and audited.
- Git hosting is source control only, not the production security boundary or hosting dependency.

## Local development prerequisites (to be selected during implementation)
- Node.js LTS and a TypeScript web stack.
- PostgreSQL with row-level security (RLS).
- Object storage only for the restricted exceptional audio/evidence workflow; ordinary customer uploads remain disabled.
- A managed secrets store in deployed environments.

## Environment
Copy `.env.example` to a local environment file only after choosing the deployment stack. Never commit real secrets.

# Architecture Decision Log

## Accepted
- Modular Monolith as the initial architecture.
- Five-layer separation: UI/portals, domain engines, shared engines, AI orchestration, PostgreSQL/PostGIS + platform services.
- EGID-operated integrated brokerage model.
- Initial real-estate scope: industrial real estate only.
- Arabic and English across the platform, including bilingual printing/export.
- Structured data intake as the default; no general customer file uploads.
- Media publishing restricted to administration.
- Synthetic demo data for initial testing.
- Audio test behavior: transcription plus protected retention of original recording.

## Pending explicit decision
- Production hosting and domain.
- Production database/auth configuration and backup policy.
- Privacy notice, consent language, and retention periods.
- Payment provider and production settlement workflow.
- Final module-specific fees, commissions, and service-level commitments.

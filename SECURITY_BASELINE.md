# Security & Privacy Baseline

## Mandatory controls before any real data
1. Threat model covering account takeover, IDOR/BOLA, privilege escalation, injection, XSS, CSRF, SSRF, file abuse, data leakage, prompt injection, and integration compromise.
2. MFA for administrators and privileged staff; secure session rotation and revocation.
3. RBAC plus resource-level authorization (organization, case, property, and field scope).
4. PostgreSQL RLS tested with positive and negative cross-tenant cases. Application checks are additional, not a replacement.
5. Server-side module-state enforcement and fail-closed behavior.
6. Encryption in transit and at rest; managed secrets; key rotation; backups with restore tests.
7. Append-only audit trail for privileged actions, approvals, exports, access to restricted recordings, and admin changes.
8. Rate limits, abuse detection, input validation, output encoding, secure headers, CSRF protections where cookie sessions are used.
9. Dependency and container scanning; signed/reviewed deployment artifacts; separate dev/test/prod environments.
10. Incident response plan, data classification, retention schedule, and tested deletion workflow.

## Restricted media vault
- Separate storage bucket/account and service role from normal application assets.
- No public ACLs; no permanent public URLs.
- Uploads disabled by default. Exceptional uploads enter quarantine.
- Malware scanning and human review before release.
- Audio access requires case-scoped permission and is logged.
- Retention is policy-configured; the example `.env` value is a placeholder, not an approved legal retention period.

## AI agent security
- Treat customer content, web pages, messages, and uploaded evidence as untrusted input.
- No agent receives broad database credentials.
- Tool allowlists, scoped identities, quotas, and explicit approval gates.
- Agents cannot independently send official communications, change legal status, execute payments, sign contracts, or publish market claims.
- Record model/version, prompt/template version, tool calls, sources, confidence, and human reviewer for consequential outputs.

## Required security tests
- Anonymous access to every protected endpoint is denied.
- Customer A cannot read or mutate Customer B records by changing IDs.
- Staff cannot access cases outside assigned scope unless explicitly authorized.
- Paused module rejects direct API calls.
- Customer file/image/video upload endpoints are absent or reject requests by default.
- Quarantined objects are not downloadable by customer or ordinary staff.
- Audio access expires and produces an audit event.
- Export permissions and bilingual document generation are tested for data leakage.

## Important
This is a baseline, not a security certification. A qualified security review and independent penetration test are required before production.

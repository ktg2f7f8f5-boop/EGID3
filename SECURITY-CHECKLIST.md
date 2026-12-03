# Security & Privacy Release Checklist

## Access control
- [ ] Every API operation checks authorization server-side.
- [ ] Database row-level policies are enabled and tested where applicable.
- [ ] Admin routes and data are inaccessible to ordinary accounts.
- [ ] Sensitive reads and all privileged writes are audited.

## Intake and uploads
- [ ] Public structured-data forms validate server-side.
- [ ] General customer file uploads are disabled.
- [ ] Media publishing is admin-only.
- [ ] Any later exceptional evidence-upload workflow uses quarantine and malware scanning.

## Data protection
- [ ] No real personal data in fixtures or screenshots.
- [ ] No secrets in source control or build artifacts.
- [ ] Private storage by default.
- [ ] Retention/deletion rules are documented before production.
- [ ] Audio originals are inaccessible through public URLs.

## Application security
- [ ] Authentication endpoints are rate-limited.
- [ ] Input validation and output encoding are in place.
- [ ] Database queries are parameterized.
- [ ] Dependencies and source are scanned in CI.
- [ ] Backup and restore procedures are tested.
- [ ] Security tests cover cross-role and cross-tenant access.

## Release gate
Do not connect production data or enable public launch until all applicable checks pass and the unresolved production decisions in `docs/IMPLEMENTATION-BASELINE.md` are closed.

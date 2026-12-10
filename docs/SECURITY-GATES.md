# Security gates before real customer data
- [ ] Approve least-privilege role matrix for every DocType.
- [ ] Implement investor-to-user identity mapping; never trust investor IDs supplied by browser.
- [ ] Add record-level authorization and test cross-investor isolation.
- [ ] Keep internal notes and contact/verification data out of public APIs.
- [ ] Keep evidence attachments private; add scanning, quarantine, retention and audit before enabling uploads.
- [ ] Keep secrets in deployment secret stores.
- [ ] Add audit events, rate limits, encrypted backups and restoration tests.
- [ ] Run dependency, static-analysis, authorization and penetration tests before production.
- [ ] Use synthetic-only fixtures.

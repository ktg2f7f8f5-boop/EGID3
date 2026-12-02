# Codex Execution Plan

Execute one phase at a time. Do not silently skip acceptance criteria. Each phase must end with a summary of changed files, commands run, test results, known gaps, and a commit-ready diff.

## Phase 0 — Repository and engineering controls
- Inspect the repository and existing stack before changing files.
- Establish lint, formatting, type-check, unit-test, and secret-scanning commands.
- Add CI checks; keep deployment credentials out of source control.
- Output: repository map and verified local development instructions.

## Phase 1 — Identity, organizations, authorization
- Implement authentication adapter, user profiles, organizations, role/permission model.
- Implement resource-level authorization and database RLS policies.
- Add cross-organization negative tests before building customer workflows.

## Phase 2 — Module registry and admin governance
- Implement module lifecycle state and server-side enforcement.
- Add admin-only state transitions and audit events.
- Test direct API access to every non-enabled module.

## Phase 3 — Industrial real-estate inquiry
- Implement schema validation, guided forms, range controls, location capture, and inquiry lifecycle.
- Use synthetic demo records only.
- Add matching as explainable recommendations, not automatic publication.

## Phase 4 — Bilingual experience and documents
- Add Arabic/English localization, persistent language switch, RTL/LTR support.
- Build bilingual PDF/print/export templates and single-language option.
- Test mixed-language names, numbers, dates, and long text.

## Phase 5 — Communications and restricted voice
- Implement text responses and draft/review/approve/send state machine.
- Add voice only after privacy notice, storage isolation, access control, retention, and transcription review are implemented.
- Keep all general customer file/image/video uploads disabled.

## Phase 6 — Additional sectors and workflows
- Add sector modules behind the module registry: licensing, engineering, finance/tax, experts, feasibility, company services, external offices.
- Each module gets its own requirements, permissions, tests, and lifecycle state.

## Phase 7 — Market intelligence and AI agents
- Add sourced observations with provenance, confidence, fact/estimate/analysis labels.
- Add agents as constrained draft-producing assistants with tool allowlists and human approval.
- No autonomous legal/financial/contractual execution or public publishing.

## Phase 8 — Security hardening and release candidate
- Threat model, dependency/container scans, access review, backup restore, audit review.
- Independent penetration test and remediation.
- Production readiness review and operational runbooks.

## Codex operating rules
- Read project docs before coding.
- Ask before changing an approved business rule or adding a new external dependency.
- Never invent test success; paste exact command and result.
- Never use real customer data in demo fixtures.
- Never enable uploads, external integrations, or public publishing without explicit approval.

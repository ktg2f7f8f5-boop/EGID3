# API Contract Sketch (implementation-neutral)

All endpoints require authenticated identity unless explicitly marked public. Use versioned routes and structured error codes.

| Method | Route | Purpose | Key authorization |
|---|---|---|---|
| POST | `/api/v1/inquiries` | Create inquiry | Customer identity; module enabled |
| GET | `/api/v1/inquiries/{id}` | Read own inquiry | Case ownership / assigned staff |
| PATCH | `/api/v1/inquiries/{id}` | Update permitted fields | Field-level policy and workflow state |
| POST | `/api/v1/inquiries/{id}/voice` | Exceptional voice submission | Voice enabled; scoped upload token; quarantine |
| POST | `/api/v1/inquiries/{id}/responses/drafts` | Create official reply draft | Authorized staff |
| POST | `/api/v1/responses/{id}/approve` | Approve reply | Reviewer role; separation of duties |
| POST | `/api/v1/responses/{id}/send` | Deliver approved reply | Approved state; authorized sender |
| GET | `/api/v1/modules` | Read module states | Authenticated; public subset only if approved |
| PATCH | `/api/v1/admin/modules/{key}` | Change module state | Platform administrator + audit |

## Common rules
- Validate request schema server-side.
- Return generic authorization failures without disclosing record existence.
- Use idempotency keys for operations that may be retried.
- Apply pagination and bounded filters to list endpoints.
- Never accept arbitrary storage paths or client-supplied authorization claims.
- Record correlation IDs and audit consequential state changes.

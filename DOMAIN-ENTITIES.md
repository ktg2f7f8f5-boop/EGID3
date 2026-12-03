# Initial Domain Entity Inventory

This is an entity inventory, not a finalized physical schema.

## Industrial real estate
- `industrial_property`
- `property_owner`
- `owner_authorization`
- `property_offer`
- `property_verification`
- `property_location` (GIS/PostGIS reference)

## Brokerage operations
- `client`
- `brokerage_assignment`
- `property_visit`
- `visit_outcome`
- `negotiation`
- `deal`
- `commission_record`

## Cross-platform
- `user_account`
- `role` / `permission`
- `audit_event`
- `service_request`
- `project_file`
- `document_export`
- `notification`

Use stable IDs, explicit lifecycle statuses, created/updated timestamps, and actor attribution. Add tenant/organization boundaries where the approved business model requires them. Avoid storing duplicate copies of authoritative records in multiple modules; use references and governed interfaces.

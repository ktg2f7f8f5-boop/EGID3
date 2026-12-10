app_name = "egid"
app_title = "EGID"
app_publisher = "EGID"
app_description = "Egypt Gate for Industrial Development"
app_email = ""
app_license = "Proprietary"

app_include_css = []
app_include_js = []

permission_query_conditions = {
    "Investor Profile": "egid.permissions.investor_profile_query",
    "Industrial Asset": "egid.permissions.industrial_asset_query",
    "Brokerage Request": "egid.permissions.brokerage_request_query",
    "Investor Journey": "egid.permissions.investor_journey_query",
    "Professional Service Request": "egid.permissions.professional_service_request_query",
    "Investor Appointment": "egid.permissions.investor_appointment_query",
    "Expert Session": "egid.permissions.expert_session_query",
    "Expert Availability": "egid.permissions.expert_availability_query",
    "EGID Audit Event": "egid.permissions.egid_audit_event_query",
    "EGID Finance Handoff": "egid.permissions.egid_finance_handoff_query",
}

has_permission = {
    "Investor Profile": "egid.permissions.has_permission",
    "Industrial Asset": "egid.permissions.has_permission",
    "Brokerage Request": "egid.permissions.has_permission",
    "Investor Journey": "egid.permissions.has_permission",
    "Professional Service Request": "egid.permissions.has_permission",
    "Investor Appointment": "egid.permissions.has_permission",
    "Expert Session": "egid.permissions.has_permission",
    "Expert Availability": "egid.permissions.has_permission",
    "EGID Audit Event": "egid.permissions.has_permission",
    "EGID Finance Handoff": "egid.permissions.has_permission",
}

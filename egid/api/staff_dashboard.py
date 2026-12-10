import frappe

STAFF_ROLES = {"EGID Case Officer", "EGID Reviewer", "EGID Manager"}


def _require_staff(manager_only=False):
    roles = set(frappe.get_roles(frappe.session.user))
    allowed = {"EGID Manager"} if manager_only else STAFF_ROLES
    if frappe.session.user == "Guest" or not roles.intersection(allowed):
        frappe.throw("You are not authorized to access the EGID staff dashboard.", frappe.PermissionError)


@frappe.whitelist()
def get_overview():
    _require_staff()
    return {
        "assets_pending_review": frappe.db.count("Industrial Asset", {"listing_status": "Pending Review"}),
        "brokerage_open": frappe.db.count("Brokerage Request", {"request_status": ["in", ["Submitted", "Under Review", "Qualified", "Assigned", "Visit Scheduled", "Negotiation"]]}),
        "services_open": frappe.db.count("Professional Service Request", {"request_status": ["in", ["Submitted", "Under Review", "In Progress", "Awaiting Investor"]]}),
        "appointments_requested": frappe.db.count("Investor Appointment", {"appointment_status": "Requested"}),
        "journeys_active": frappe.db.count("Investor Journey", {"journey_status": "In Progress"}),
    }


@frappe.whitelist()
def get_audit_events(start=0, page_length=50):
    _require_staff(manager_only=True)
    try:
        start = max(int(start), 0)
        page_length = min(max(int(page_length), 1), 100)
    except (TypeError, ValueError):
        frappe.throw("Pagination values must be integers.")
    return frappe.get_all(
        "EGID Audit Event",
        fields=["name", "event_type", "reference_doctype", "reference_name", "actor", "event_timestamp", "details"],
        order_by="event_timestamp desc", start=start, page_length=page_length,
    )

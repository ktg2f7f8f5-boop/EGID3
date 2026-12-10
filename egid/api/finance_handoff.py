import frappe
from frappe.utils import escape_html, now_datetime
from egid.audit import record_event

ELIGIBLE_SOURCES = {
    "Brokerage Request": ("request_status", "Won"),
    "Professional Service Request": ("request_status", "Completed"),
}
HANDOFF_PURPOSES = {"Commercial Closeout", "Billing Review", "Procurement Review"}


def _require_manager():
    if frappe.session.user == "Guest" or "EGID Manager" not in set(frappe.get_roles(frappe.session.user)):
        frappe.throw("Only EGID Managers may create or inspect ERPNext handoffs.", frappe.PermissionError)


@frappe.whitelist()
def create_finance_handoff(source_doctype, source_name, handoff_purpose, justification=None):
    _require_manager()
    rule = ELIGIBLE_SOURCES.get(source_doctype)
    if not rule or handoff_purpose not in HANDOFF_PURPOSES:
        frappe.throw("Unsupported handoff source or purpose.")
    source = frappe.get_doc(source_doctype, source_name)
    if getattr(source, rule[0], None) != rule[1]:
        frappe.throw("The source request has not reached an eligible business status.")
    duplicate = frappe.db.exists("EGID Finance Handoff", {
        "source_doctype": source_doctype, "source_name": source_name,
        "handoff_purpose": handoff_purpose, "handoff_status": "Pending Review",
    })
    if duplicate:
        frappe.throw("A pending handoff already exists for this source and purpose.")
    investor = getattr(source, "investor", None)
    if not investor:
        frappe.throw("The source request has no linked investor.")
    doc = frappe.get_doc({
        "doctype": "EGID Finance Handoff", "source_doctype": source_doctype,
        "source_name": source_name, "investor": investor,
        "handoff_purpose": handoff_purpose, "handoff_status": "Pending Review",
        "justification": escape_html(str(justification)[:2000]) if justification else None,
        "requested_by": frappe.session.user, "requested_at": now_datetime(),
    })
    doc.insert(ignore_permissions=True)
    record_event("ERPNext Handoff Requested", source_doctype, source_name, doc.name)
    return {"name": doc.name, "handoff_status": doc.handoff_status}


@frappe.whitelist()
def list_finance_handoffs(start=0, page_length=50):
    _require_manager()
    try:
        start = max(int(start), 0)
        page_length = min(max(int(page_length), 1), 100)
    except (TypeError, ValueError):
        frappe.throw("Pagination values must be integers.")
    return frappe.get_all(
        "EGID Finance Handoff",
        fields=["name", "source_doctype", "source_name", "investor", "handoff_purpose", "handoff_status", "requested_by", "requested_at", "reviewed_by", "reviewed_at", "review_notes"],
        order_by="requested_at desc", start=start, page_length=page_length,
    )

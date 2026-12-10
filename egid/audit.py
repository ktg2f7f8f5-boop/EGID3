import frappe
from frappe.utils import escape_html, now_datetime


def record_event(event_type, reference_doctype, reference_name, details=None):
    doc = frappe.get_doc({
        "doctype": "EGID Audit Event",
        "event_type": str(event_type)[:80],
        "reference_doctype": str(reference_doctype)[:140],
        "reference_name": str(reference_name)[:140],
        "actor": frappe.session.user,
        "event_timestamp": now_datetime(),
        "details": escape_html(str(details)[:2000]) if details else None,
    })
    doc.insert(ignore_permissions=True)
    return doc.name

import frappe
from frappe.utils import escape_html, get_datetime, now_datetime

APPOINTMENT_TYPES = {"Site Visit", "Project Consultation", "Technical Consultation", "Licensing Consultation", "Other"}
INVESTOR_FIELDS = [
    "name", "journey", "appointment_type", "preferred_start", "preferred_end",
    "appointment_status", "confirmed_start", "confirmed_end", "location",
    "meeting_url", "requested_at",
]


def _investor_profile():
    user = frappe.session.user
    if not user or user == "Guest" or "EGID Investor" not in set(frappe.get_roles(user)):
        frappe.throw("An authenticated EGID Investor account is required.", frappe.PermissionError)
    profile = frappe.db.get_value("Investor Profile", {"user": user}, "name")
    if not profile:
        frappe.throw("No investor profile is linked to this account.", frappe.PermissionError)
    return profile


def _payload(value):
    if isinstance(value, str):
        try:
            value = frappe.parse_json(value) or {}
        except Exception:
            frappe.throw("Appointment payload must be valid JSON.")
    if not isinstance(value, dict):
        frappe.throw("Appointment payload must be an object.")
    return value


@frappe.whitelist()
def get_my_appointments():
    investor = _investor_profile()
    return frappe.get_all(
        "Investor Appointment",
        filters={"investor": investor},
        fields=INVESTOR_FIELDS,
        order_by="requested_at desc",
        limit_page_length=50,
    )


@frappe.whitelist()
def request_appointment(payload=None):
    investor = _investor_profile()
    data = _payload(payload)
    appointment_type = (data.get("appointment_type") or "").strip()
    if appointment_type not in APPOINTMENT_TYPES:
        frappe.throw("Unsupported appointment type.")
    journey = (data.get("journey") or "").strip()
    if journey and frappe.db.get_value("Investor Journey", journey, "investor") != investor:
        frappe.throw("The selected journey does not belong to this investor.", frappe.PermissionError)
    preferred_start = data.get("preferred_start") or None
    preferred_end = data.get("preferred_end") or None
    if bool(preferred_start) != bool(preferred_end):
        frappe.throw("Provide both preferred start and end, or leave both empty.")
    if preferred_start and get_datetime(preferred_end) <= get_datetime(preferred_start):
        frappe.throw("Preferred end must be later than preferred start.")
    notes = (data.get("investor_notes") or "").strip()
    if len(notes) > 2000:
        frappe.throw("Appointment notes exceed the 2000 character limit.")
    doc = frappe.get_doc({
        "doctype": "Investor Appointment",
        "investor": investor,
        "journey": journey or None,
        "appointment_type": appointment_type,
        "preferred_start": preferred_start,
        "preferred_end": preferred_end,
        "appointment_status": "Requested",
        "investor_notes": escape_html(notes) if notes else None,
        "requested_at": now_datetime(),
    })
    doc.insert(ignore_permissions=True)
    return {"name": doc.name, "appointment_status": doc.appointment_status}

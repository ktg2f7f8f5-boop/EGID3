from urllib.parse import urlparse

import frappe
from frappe.utils import escape_html, get_datetime, now_datetime

from egid.audit import record_event

APPOINTMENT_TYPES = {"Site Visit", "Project Consultation", "Technical Consultation", "Licensing Consultation", "Other"}
STAFF_ROLES = {"EGID Case Officer", "EGID Reviewer", "EGID Manager", "System Manager"}
ACTIVE_STATUSES = {"Confirmed", "Rescheduled"}
TRANSITIONS = {
    "Requested": {"Confirmed", "Cancelled"},
    "Confirmed": {"Rescheduled", "Cancelled", "Completed"},
    "Rescheduled": {"Confirmed", "Cancelled", "Completed"},
    "Cancelled": set(),
    "Completed": set(),
}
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


def _staff_user():
    user = frappe.session.user
    if not user or user == "Guest" or not (set(frappe.get_roles(user)) & STAFF_ROLES):
        frappe.throw("An authorized EGID staff account is required.", frappe.PermissionError)
    return user


def _payload(value):
    if isinstance(value, str):
        try:
            value = frappe.parse_json(value) or {}
        except Exception:
            frappe.throw("Appointment payload must be valid JSON.")
    if not isinstance(value, dict):
        frappe.throw("Appointment payload must be an object.")
    return value


def _validate_range(start, end, label):
    if bool(start) != bool(end):
        frappe.throw(f"Both {label} start and end must be provided.")
    if start and get_datetime(end) <= get_datetime(start):
        frappe.throw(f"{label} end must be later than start.")


def _validate_no_conflict(start, end, exclude=None):
    """Reject overlapping confirmed appointments; the current schema has no staff/resource calendar."""
    if not start or not end:
        return
    sql = """
        SELECT name
        FROM `tabInvestor Appointment`
        WHERE appointment_status IN ('Confirmed', 'Rescheduled')
          AND confirmed_start < %(end)s
          AND confirmed_end > %(start)s
    """
    values = {"start": get_datetime(start), "end": get_datetime(end)}
    if exclude:
        sql += " AND name != %(exclude)s"
        values["exclude"] = exclude
    sql += " LIMIT 1"
    conflict = frappe.db.sql(sql, values, as_dict=True)
    if conflict:
        frappe.throw("This time conflicts with another confirmed appointment. Choose a different time.")


def _validate_meeting_url(value):
    value = (value or "").strip()
    if not value:
        return None
    parsed = urlparse(value)
    if parsed.scheme not in {"https", "http"} or not parsed.netloc:
        frappe.throw("Meeting URL must be a valid HTTP or HTTPS URL.")
    if len(value) > 500:
        frappe.throw("Meeting URL exceeds the 500 character limit.")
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
    _validate_range(preferred_start, preferred_end, "Preferred")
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
    record_event("Investor Appointment Requested", "Investor Appointment", doc.name, appointment_type + "; journey=" + (journey or "unlinked"))
    return {"name": doc.name, "appointment_status": doc.appointment_status}


@frappe.whitelist()
def update_appointment(appointment_name=None, payload=None):
    """Staff-only lifecycle action for confirming, rescheduling, cancelling, or completing an appointment."""
    _staff_user()
    appointment_name = (appointment_name or "").strip()
    if not appointment_name:
        frappe.throw("Appointment name is required.")
    data = _payload(payload)
    allowed_fields = {"appointment_status", "confirmed_start", "confirmed_end", "location", "meeting_url"}
    unknown = set(data) - allowed_fields
    if unknown:
        frappe.throw("Unsupported appointment update field(s): " + ", ".join(sorted(unknown)))

    doc = frappe.get_doc("Investor Appointment", appointment_name)
    doc.check_permission("write")
    current = doc.appointment_status
    old_start = doc.confirmed_start
    old_end = doc.confirmed_end
    requested_status = data.get("appointment_status")
    if requested_status is not None and not isinstance(requested_status, str):
        frappe.throw("Appointment status must be text.")
    next_status = (requested_status or current).strip()
    if next_status != current and next_status not in TRANSITIONS.get(current, set()):
        frappe.throw(f"Invalid appointment status transition: {current} -> {next_status}.")

    start = data.get("confirmed_start", doc.confirmed_start)
    end = data.get("confirmed_end", doc.confirmed_end)
    if next_status in ACTIVE_STATUSES:
        _validate_range(start, end, "Confirmed")
        if not start or not end:
            frappe.throw("A confirmed appointment requires both confirmed start and end.")
        _validate_no_conflict(start, end, exclude=doc.name)
    elif "confirmed_start" in data or "confirmed_end" in data:
        _validate_range(start, end, "Confirmed")

    if "location" in data:
        location = (data.get("location") or "").strip()
        if len(location) > 255:
            frappe.throw("Location exceeds the 255 character limit.")
        doc.location = location or None
    if "meeting_url" in data:
        doc.meeting_url = _validate_meeting_url(data.get("meeting_url"))

    doc.confirmed_start = start
    doc.confirmed_end = end
    doc.appointment_status = next_status
    doc.save()
    changed = []
    if next_status != current:
        changed.append("status " + current + " -> " + next_status)
    if start != old_start or end != old_end:
        changed.append("confirmed schedule changed")
    if "location" in data:
        changed.append("location updated")
    if "meeting_url" in data:
        changed.append("meeting URL updated")
    if changed:
        record_event("Investor Appointment Updated", "Investor Appointment", doc.name, "; ".join(changed))
    return {
        "name": doc.name,
        "appointment_status": doc.appointment_status,
        "confirmed_start": doc.confirmed_start,
        "confirmed_end": doc.confirmed_end,
    }

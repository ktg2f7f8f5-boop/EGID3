from urllib.parse import urlparse

import frappe
from frappe.utils import get_datetime, now_datetime

STAFF_ROLES = {"EGID Case Officer", "EGID Reviewer", "EGID Manager", "System Manager"}
PROVIDER_ROLE = "EGID Service Provider"
ACTIVE = {"Confirmed", "Rescheduled"}
TRANSITIONS = {
    "Requested": {"Proposed", "Confirmed", "Cancelled"},
    "Proposed": {"Confirmed", "Rescheduled", "Cancelled"},
    "Confirmed": {"Rescheduled", "Cancelled", "Completed"},
    "Rescheduled": {"Confirmed", "Cancelled", "Completed"},
    "Cancelled": set(),
    "Completed": set(),
}
FIELDS = ["name", "investor", "service_request", "expert_user", "session_type",
          "preferred_start", "preferred_end", "scheduled_start", "scheduled_end",
          "session_status", "session_mode", "location", "meeting_url", "requested_at"]


def _roles():
    user = frappe.session.user
    if not user or user == "Guest":
        frappe.throw("Authentication is required.", frappe.PermissionError)
    return user, set(frappe.get_roles(user))


def _investor():
    user, roles = _roles()
    if "EGID Investor" not in roles:
        frappe.throw("An EGID Investor account is required.", frappe.PermissionError)
    profile = frappe.db.get_value("Investor Profile", {"user": user}, "name")
    if not profile:
        frappe.throw("No investor profile is linked to this account.", frappe.PermissionError)
    return profile


def _data(payload):
    if isinstance(payload, str):
        payload = frappe.parse_json(payload)
    if not isinstance(payload, dict):
        frappe.throw("Payload must be a JSON object.")
    return payload


def _range(start, end, label, required=False):
    if bool(start) != bool(end):
        frappe.throw(f"Both {label} start and end are required together.")
    if required and not (start and end):
        frappe.throw(f"{label} start and end are required.")
    if start and get_datetime(end) <= get_datetime(start):
        frappe.throw(f"{label} end must be later than start.")


def _url(value):
    value = (value or "").strip()
    if not value:
        return None
    parsed = urlparse(value)
    if parsed.scheme not in {"https", "http"} or not parsed.netloc or len(value) > 500:
        frappe.throw("Meeting URL must be a valid HTTP(S) URL of at most 500 characters.")
    return value


def _check_expert_conflict(expert, start, end, exclude=None):
    if not (expert and start and end):
        return
    sql = """SELECT name FROM `tabExpert Session`
             WHERE expert_user = %(expert)s
               AND session_status IN ('Confirmed', 'Rescheduled')
               AND scheduled_start < %(end)s AND scheduled_end > %(start)s"""
    values = {"expert": expert, "start": get_datetime(start), "end": get_datetime(end)}
    if exclude:
        sql += " AND name != %(exclude)s"
        values["exclude"] = exclude
    sql += " LIMIT 1"
    if frappe.db.sql(sql, values):
        frappe.throw("This expert already has a confirmed session during that time.")


@frappe.whitelist()
def request_expert_session(payload=None):
    investor = _investor()
    data = _data(payload)
    allowed = {"service_request", "session_type", "preferred_start", "preferred_end", "session_mode", "investor_notes"}
    if set(data) - allowed:
        frappe.throw("Unsupported session request field.")
    service_request = (data.get("service_request") or "").strip()
    owner = frappe.db.get_value("Professional Service Request", service_request, "investor")
    if not owner or owner != investor:
        frappe.throw("The service request does not belong to this investor.", frappe.PermissionError)
    session_type = (data.get("session_type") or "").strip()
    valid_types = {"Consultation", "Technical Review", "Legal Consultation", "Financial Consultation", "Engineering Consultation", "Licensing Consultation", "Other"}
    if session_type not in valid_types:
        frappe.throw("Unsupported expert session type.")
    _range(data.get("preferred_start"), data.get("preferred_end"), "Preferred")
    notes = (data.get("investor_notes") or "").strip()
    if len(notes) > 2000:
        frappe.throw("Client notes exceed 2000 characters.")
    mode = data.get("session_mode") or None
    if mode and mode not in {"Online", "In Person", "Phone"}:
        frappe.throw("Unsupported session mode.")
    doc = frappe.get_doc({
        "doctype": "Expert Session", "investor": investor,
        "service_request": service_request, "session_type": session_type,
        "preferred_start": data.get("preferred_start"), "preferred_end": data.get("preferred_end"),
        "session_mode": mode, "investor_notes": notes or None,
        "session_status": "Requested", "requested_at": now_datetime()
    })
    doc.insert(ignore_permissions=True)
    return {"name": doc.name, "session_status": doc.session_status}


@frappe.whitelist()
def get_my_expert_sessions():
    investor = None
    user, roles = _roles()
    filters = []
    if "EGID Investor" in roles:
        investor = frappe.db.get_value("Investor Profile", {"user": user}, "name")
        if investor:
            filters.append({"investor": investor})
    if PROVIDER_ROLE in roles:
        filters.append({"expert_user": user})
    if roles & STAFF_ROLES:
        filters = [{}]
    if not filters:
        frappe.throw("No authorized EGID session role is assigned.", frappe.PermissionError)
    rows = {}
    for condition in filters:
        for row in frappe.get_all("Expert Session", filters=condition, fields=FIELDS, order_by="requested_at desc", limit_page_length=100):
            rows[row.name] = row
    return list(rows.values())


@frappe.whitelist()
def manage_expert_session(session_name=None, payload=None):
    user, roles = _roles()
    data = _data(payload)
    allowed = {"session_status", "expert_user", "scheduled_start", "scheduled_end", "session_mode", "location", "meeting_url"}
    if set(data) - allowed:
        frappe.throw("Unsupported session update field.")
    doc = frappe.get_doc("Expert Session", (session_name or "").strip())
    is_staff = bool(roles & STAFF_ROLES)
    is_assigned_provider = PROVIDER_ROLE in roles and doc.expert_user == user
    if not (is_staff or is_assigned_provider):
        frappe.throw("Only EGID staff or the assigned expert may manage this session.", frappe.PermissionError)
    doc.check_permission("write")
    if "expert_user" in data:
        if not is_staff:
            frappe.throw("Only EGID staff may assign an expert.", frappe.PermissionError)
        expert = data.get("expert_user") or None
        if expert and PROVIDER_ROLE not in set(frappe.get_roles(expert)):
            frappe.throw("The selected user does not have the EGID Service Provider role.")
        doc.expert_user = expert
    current = doc.session_status
    requested = data.get("session_status", current)
    if not isinstance(requested, str) or requested not in TRANSITIONS and requested != current:
        frappe.throw("Invalid session status.")
    if requested != current and requested not in TRANSITIONS.get(current, set()):
        frappe.throw(f"Invalid session transition: {current} -> {requested}.")
    start = data.get("scheduled_start", doc.scheduled_start)
    end = data.get("scheduled_end", doc.scheduled_end)
    if requested in ACTIVE:
        _range(start, end, "Scheduled", required=True)
        if not doc.expert_user:
            frappe.throw("Assign an expert before confirming the session.")
        _check_expert_conflict(doc.expert_user, start, end, exclude=doc.name)
    else:
        _range(start, end, "Scheduled")
    doc.scheduled_start, doc.scheduled_end = start, end
    doc.session_status = requested
    if "session_mode" in data:
        mode = data.get("session_mode") or None
        if mode and mode not in {"Online", "In Person", "Phone"}:
            frappe.throw("Unsupported session mode.")
        doc.session_mode = mode
    if "location" in data:
        location = (data.get("location") or "").strip()
        if len(location) > 255:
            frappe.throw("Location exceeds 255 characters.")
        doc.location = location or None
    if "meeting_url" in data:
        doc.meeting_url = _url(data.get("meeting_url"))
    doc.save()
    if "expert_user" in data:
        frappe.db.set_value("Professional Service Request", doc.service_request, "assigned_to", doc.expert_user)
    return {"name": doc.name, "session_status": doc.session_status, "expert_user": doc.expert_user,
            "scheduled_start": doc.scheduled_start, "scheduled_end": doc.scheduled_end}

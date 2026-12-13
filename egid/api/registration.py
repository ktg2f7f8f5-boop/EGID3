import re

import frappe
from frappe.utils import now_datetime

from egid.audit import record_event


ALLOWED_INVESTOR_TYPES = {"Individual", "Company", "Consortium", "Other"}


def _payload(value):
    if isinstance(value, str):
        try:
            value = frappe.parse_json(value) or {}
        except Exception:
            frappe.throw("Registration data must be valid JSON.")
    if not isinstance(value, dict):
        frappe.throw("Registration data must be an object.")
    return value


@frappe.whitelist(allow_guest=True)
def submit_investor_registration(payload=None):
    """Create a pending investor application only; never creates a login or grants roles."""
    data = _payload(payload)
    allowed = {"full_name", "investor_type", "email", "phone", "country"}
    if set(data) - allowed:
        frappe.throw("Unsupported registration fields were supplied.")
    full_name = data.get("full_name")
    investor_type = data.get("investor_type") or "Individual"
    email = data.get("email") or ""
    phone = data.get("phone") or ""
    country = data.get("country") or ""
    if not all(isinstance(v, str) for v in (full_name, investor_type, email, phone, country)):
        frappe.throw("Registration fields must be text values.")
    full_name, email, phone, country = full_name.strip(), email.strip().lower(), phone.strip(), country.strip()
    if not full_name or len(full_name) > 140:
        frappe.throw("A valid full name is required.")
    if investor_type not in ALLOWED_INVESTOR_TYPES:
        frappe.throw("Unsupported investor type.")
    if not email and not phone:
        frappe.throw("Provide an email address or phone number.")
    if email and (len(email) > 140 or not re.fullmatch(r"[^\s@]+@[^\s@]+\.[^\s@]+", email)):
        frappe.throw("A valid email address is required.")
    if phone and not re.fullmatch(r"\+?[0-9][0-9\s().-]{7,18}", phone):
        frappe.throw("A valid phone number is required.")
    if country and not frappe.db.exists("Country", country):
        frappe.throw("The selected country is not valid.")
    filters = []
    if email:
        filters.append({"email": email, "application_status": ["in", ["Pending Review", "Approved"]]})
    if phone:
        filters.append({"phone": phone, "application_status": ["in", ["Pending Review", "Approved"]]})
    if any(frappe.db.exists("Investor Registration Request", f) for f in filters):
        frappe.throw("A registration request already exists for this email or phone.")
    doc = frappe.get_doc({
        "doctype": "Investor Registration Request",
        "full_name": full_name,
        "investor_type": investor_type,
        "email": email or None,
        "phone": phone or None,
        "country": country or None,
        "application_status": "Pending Review",
    })
    doc.insert(ignore_permissions=True)
    record_event("Investor Registration Submitted", "Investor Registration Request", doc.name, "Pending Review")
    return {"request_id": doc.name, "application_status": doc.application_status, "message": "Registration received for EGID review."}



@frappe.whitelist()
def review_investor_registration(name, decision, notes=None):
    """Staff approval creates a Website User with only EGID Investor role and links its profile."""
    reviewer = frappe.session.user
    allowed_roles = {"EGID Reviewer", "EGID Manager", "System Manager"}
    if reviewer == "Guest" or not set(frappe.get_roles(reviewer)).intersection(allowed_roles):
        frappe.throw("Only authorized EGID reviewers may process registration requests.", frappe.PermissionError)
    if not isinstance(name, str) or not name.strip():
        frappe.throw("Registration request name is required.")
    if decision not in {"Approve", "Reject"}:
        frappe.throw("Decision must be Approve or Reject.")
    if notes is not None and not isinstance(notes, str):
        frappe.throw("Review notes must be text.")
    request = frappe.get_doc("Investor Registration Request", name.strip())
    if request.application_status != "Pending Review":
        frappe.throw("Only pending registration requests can be reviewed.")
    request.reviewed_by = reviewer
    request.reviewed_on = now_datetime()
    request.review_notes = (notes or "").strip()[:2000] or None
    if decision == "Reject":
        request.application_status = "Rejected"
        request.save(ignore_permissions=True)
        record_event("Investor Registration Rejected", "Investor Registration Request", request.name, "Rejected by authorized reviewer")
        return {"request_id": request.name, "application_status": request.application_status}
    email = (request.email or "").strip().lower()
    if not email or not re.fullmatch(r"[^\\s@]+@[^\\s@]+\\.[^\\s@]+", email):
        frappe.throw("A valid email is required before an investor account can be activated.")
    if frappe.db.exists("User", email):
        frappe.throw("A Frappe user already exists for this email.")
    if not frappe.db.exists("Role", "EGID Investor"):
        frappe.throw("The EGID Investor role is not installed.")
    user = frappe.get_doc({
        "doctype": "User",
        "email": email,
        "first_name": request.full_name,
        "enabled": 1,
        "user_type": "Website User",
        "send_welcome_email": 1,
        "roles": [{"role": "EGID Investor"}],
    })
    user.insert(ignore_permissions=True)
    profile = frappe.get_doc({
        "doctype": "Investor Profile",
        "user": user.name,
        "investor_name": request.full_name,
        "investor_type": request.investor_type,
        "primary_email": email,
        "primary_phone": request.phone,
        "country": request.country,
        "verification_status": "Verified",
        "profile_status": "Active",
    })
    profile.insert(ignore_permissions=True)
    request.application_status = "Approved"
    request.save(ignore_permissions=True)
    record_event("Investor Registration Approved", "Investor Registration Request", request.name, "Investor profile " + profile.name + " created")
    return {"request_id": request.name, "application_status": request.application_status, "user": user.name, "investor_profile": profile.name}

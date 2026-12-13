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
